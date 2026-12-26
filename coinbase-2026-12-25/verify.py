"""Reconcile the preserved case registers offline. Run with Python 3.9+."""
import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 60
ROOT = Path(__file__).resolve().parent
D = Decimal
HASH = re.compile(r"0x[0-9a-fA-F]{64}")
ADDRESS = re.compile(r"0x[0-9a-fA-F]{40}")
DAI = "0x6b175474e89094c44da98b954eedeac495271d0f"
CBBTC = "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf"
USDC = {
    "Ethereum": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
    "Base": "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913",
    "Arbitrum": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
    "Optimism": "0x0b2c639c533813f4aa9d7837caf62653d097ff85",
}

def rows(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))

def require(ok, description):
    if not ok:
        raise ValueError(description)

def total(records, field):
    return sum((D(row[field]) for row in records), D(0))

def verify_withdrawals(pairs):
    events = rows("withdrawals.csv")
    keys = set()
    transactions = set()
    funds = defaultdict(lambda: defaultdict(Decimal))
    for row in events:
        net, asset = row["network"], row["symbol"]
        tx, index = row["tx_hash"], int(row["log_index"])
        source = row["token_sender"]
        require(HASH.fullmatch(tx) and ADDRESS.fullmatch(source) and index >= 0, "Invalid event identifier")
        require((net, tx, index) not in keys, f"Repeated transfer {tx} log {index}")
        keys.add((net, tx, index))
        transactions.add((net, tx))
        require(row["token_recipient"] == pairs[row["pair_id"]][0], "Wrong payout recipient")
        require("2026-12-25T07:45:49Z" <= row["utc"] <= "2026-12-25T10:01:13Z", "Outside withdrawal window")
        require(asset in ("USDC", "cbBTC"), "Unrecognized payout asset")
        require(row["token_contract"] == (USDC[net] if asset == "USDC" else CBBTC), "Wrong token contract")
        decimals = 6 if asset == "USDC" else 8
        amount = D(row["raw_units"]).scaleb(-decimals)
        require(int(row["decimals"]) == decimals and amount == D(row["amount"]) and amount > 0, "Payout units mismatch")
        funds[(net, source)][asset] += amount
    senders = rows("payout-senders.csv")
    require(len(senders) == len(funds), "Sender count mismatch")
    for row in senders:
        sender = funds[(row["network"],row["address"])]
        require(sender["USDC"] == D(row["usdc"]) and sender["cbBTC"] == D(row["cbbtc"]), "Sender ledger mismatch")
    require(len(keys) == 288 and len(transactions) == 101, "Withdrawal coverage mismatch")
    require({r["pair_id"] for r in events} == set(pairs), "Missing payout wallet")
    require(total(senders,"usdc") == D("81777893.293") and total(senders,"cbbtc") == D("115.521"), "Gross totals mismatch")
    candidate = [row for row in events if row["source_attribution"].startswith("inferred")]
    require(len(candidate) == 13 and total(candidate,"amount") == D("1191593.155"), "Inferred sender mismatch")
    print("288 payout events in 101 transactions: 81,777,893.293 USDC and 115.521 cbBTC")

def verify_bridges(pairs):
    major = rows("major-bridges.csv")
    observed = Counter(row["bridge"] for row in major)
    require(observed == {"Across":3, "Mayan":5, "Relay":8, "HiFiSwap":9}, "Major route count mismatch")
    for row in major:
        require(HASH.fullmatch(row["source_tx_hash"]) and HASH.fullmatch(row["destination_tx_hash"]), "Bad bridge hash")
        wallet = pairs[row["wallet_no"]][0]
        require(row["source_from"] == wallet == row["destination_to"], "Incorrect bridge recipient or sender")
        require(D(row["destination_raw_wei"]).scaleb(-18) == D(row["verified_destination_amount"]), "Bridge payout unit mismatch")
        if row["bridge"] == "Across":
            deposit = row["intermediate_deposit_tx_hash"]
            require(HASH.fullmatch(deposit) and deposit != row["source_tx_hash"], "Missing Across deposit")
    usdc_in = total([r for r in major if r["source_asset"] == "USDC"], "verified_source_amount")
    eth_in = total([r for r in major if r["source_asset"] == "ETH"], "verified_source_amount")
    require((usdc_in,eth_in) == (D("9014447.387448"), D("851.510177361115136926")), "Major bridge input mismatch")
    require(total(major, "verified_destination_amount") == D("6518.817711759780331415"), "Major bridge payout mismatch")
    print("25 major routes: 6,518.817711759780331415 ETH received on Ethereum")

def verify_supplementary_routes(pairs):
    small = rows("small-bridges.csv")
    major = rows("major-bridges.csv")
    counts = Counter(r["evidence_type"] for r in small)
    require(counts == {"Explorer-linked": 10, "Protocol-linked": 3, "Inferred cross-chain match": 10}, "Small-route evidence count mismatch")
    require(len({r["pair_id"] for r in small}) == 21, "Small-route recipient count mismatch")
    for row in small:
        require(row["payout_address"] == pairs[row["pair_id"]][0] == row["destination_recipient"], "Small-route recipient mismatch")
        require(row["destination_asset"] == "ETH", "Unexpected small-route output asset")
    for col in ("source_tx_hash", "destination_tx_hash"):
        require(len({r[col] for r in small + major if HASH.fullmatch(r[col])}) == 48, f"Missing or repeated {col}")
    require(total(small, "destination_amount") == D("4.366057701314349657"), "Small-route ETH total mismatch")
    print("23 supplementary routes: 4.366057701314349657 ETH received on Ethereum")


def verify_cutoff(pairs):
    activity = rows("holding-activity.csv")
    holders = {v[1] for v in pairs.values()}
    require(len(activity) == 44 and {r["holding_address"] for r in activity} == holders, "Cutoff coverage mismatch")
    for r in activity:
        require(int(r["end_block"]) == 26711704 and r["cutoff_utc"] == "2026-12-26T02:59:59Z", "Cutoff block mismatch")
        for field in ("nonce_at_cutoff", "normal_tx_sent", "internal_eth_sends", "canonical_dai_outbound"):
            require(int(r[field]) == 0, f"Unexpected {field} for {r['holding_address']}")
    eth = total(activity, "eth_at_cutoff")
    dai = total(activity, "dai_at_cutoff")
    require(eth == D("43434.687307978493494224") and dai == D("18682075.026156590335341833"), "Historical balance mismatch")
    require(sum(D(r["eth_at_cutoff"]) > 0 for r in activity) == 44, "ETH holder count mismatch")
    require(sum(D(r["dai_at_cutoff"]) > 0 for r in activity) == 6, "DAI holder count mismatch")
    moves = rows("holding-transfers.csv")
    for asset, balance, other in (("ETH", eth, "0.000003552901965798"), ("DAI", dai, "0.000350184274018100")):
        received = total([r for r in moves if r["asset"] == asset], "amount")
        require(balance - received == D(other), f"{asset} cutoff reconciliation mismatch")
    print("44 wallets: block-tagged ETH and DAI balances reconciled at Ethereum block 26,711,704")


def verify_swaps():
    case_rows = rows("ethereum-swaps-and-payouts.csv")
    earlier = rows("earlier-usdc.csv")
    for pair in ("7","8"):
        branch = [r for r in case_rows if r["branch"] == pair]
        receipts = [r for r in branch if r["event"] == "coinbase_labeled_payout"]
        swaps = [r for r in branch if r["event"] in ("cow_swap","okx_dex_router_swap")]
        sweep, = [r for r in branch if r["event"] == "transfer_to_holding"]
        opening = total([r for r in earlier if r["pair_id"] == pair], "amount")
        require(total(receipts,"amount_credited") + opening == total(swaps,"amount_debited"), f"Wallet {pair} USDC mismatch")
        difference = D(sweep["amount_debited"]) - total(swaps,"amount_credited")
        require(difference == (D(0) if pair == "7" else D("0.000575572284474114")), f"Wallet {pair} output mismatch")
    with (ROOT / "evidence/wallet-40.json").open() as f:
        w = json.load(f)
    arb = w["arbitrum_token_transfers"]
    pre = [r for r in arb if r["time"] < "2026-12-25"]
    relay, = [r for r in arb if r["to_label"] == "Relay Depository"]
    receipts = [r for r in arb if "2026-12-25" <= r["time"] < relay["time"]]
    require(total(pre,"raw") / 10**6 == D("2102.596"), "Wallet 40 opening balance mismatch")
    require(total(receipts,"raw") / 10**6 == D("385057.656"), "Wallet 40 pre-Relay receipts mismatch")
    require(total(pre + receipts,"raw") == D(relay["raw"]), "Wallet 40 bridge input mismatch")
    main, = [r for r in w["ethereum_internal_calls"] if r["time"][11:19] == "08:48:59"]
    small, = [r for r in w["ethereum_transactions"] if r["time"][11:19] == "10:03:23"]
    sweep, = [r for r in w["ethereum_transactions"] if r["time"][11:19] == "12:19:59"]
    residual = int(main["raw"]) + int(small["raw"]) - int(sweep["raw"]) - int(sweep["gas_fee_wei"])
    require(residual == 738488688000, "Wallet 40 native ETH accounting mismatch")
    print("Wallets 7, 8 and 40: opening funds, swaps and sweeps reconcile")

def verify_holdings(pairs):
    moves = rows("holding-transfers.csv")
    require(len({r["transaction_hash"] for r in moves}) == len(moves) == 51, "Holding movement count mismatch")
    for row in moves:
        require(HASH.fullmatch(row["transaction_hash"]), "Bad holding transaction hash")
        require((row["payout_address"],row["holding_address"]) == pairs[row["pair_id"]], "Unpaired sender or holder")
        require(D(row["amount_raw_18_decimals"]).scaleb(-18) == D(row["amount"]), "Holding receipt unit mismatch")
        if row["asset"] == "DAI":
            require(row["asset_identifier"] == DAI and int(row["log_index"]) >= 0, "Noncanonical DAI event")
        else:
            require(row["asset"] == "ETH" and row["asset_identifier"] == "native", "Unrecognized holding asset")
    net_eth = [r for r in moves if r["asset"] == "ETH"]
    dai = [r for r in moves if r["asset"] == "DAI"]
    require(len(net_eth) == 45 and {r["pair_id"] for r in net_eth} == set(pairs), "Native funding coverage mismatch")
    require(len(dai) == 6 and len({r["pair_id"] for r in dai}) == 6, "DAI funding coverage mismatch")
    require(total(net_eth,"amount") == D("43434.687304425591528426"), "Holding ETH total mismatch")
    require(total(dai,"amount") == D("18682075.025806406061323733"), "Holding DAI total mismatch")
    print("All 44 holding wallets: 45 ETH transactions and 6 DAI events verified against the register")

if __name__ == "__main__":
    pairs = {r["pair_id"]: (r["payout_address"], r["holding_address_ethereum"]) for r in rows("wallet-pairs.csv")}
    require(len(pairs) == 44 and len({v for p in pairs.values() for v in p}) == 88, "Wallet pair count mismatch")
    verify_withdrawals(pairs)
    verify_bridges(pairs)
    verify_supplementary_routes(pairs)
    verify_swaps()
    verify_holdings(pairs)
    verify_cutoff(pairs)
