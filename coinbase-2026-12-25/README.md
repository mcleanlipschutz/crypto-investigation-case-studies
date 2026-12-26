# Coinbase · December 25, 2026 · Four-chain withdrawal investigation

I traced **288 token transfers in 101 transactions** to 44 payout addresses on Ethereum, Base, Arbitrum One, and OP Mainnet. They received **81,777,893.293 USDC and 115.521 cbBTC** in the published withdrawal window. That supports FlashyWinter’s approximately $87.5 million estimate of gross withdrawals. Coinbase confirmed a theft of corporate funds, said customer funds were unaffected, and did not disclose a loss figure or identify the withdrawals involved. [Coinbase statement](https://x.com/CoinbaseSupport/status/2136434487609184487) · [Cointelegraph’s direct inquiry](https://cointelegraph.com/news/coinbase-christmas-day-exploit-user-funds-safe) · [Original address and bridge leads](https://medium.com/@flasywinter/coinbase-hack-analysis-of-87-5m-withdrawn-funds-10ccb81c3db7)

The common starting point is the published list of 44 payout addresses. I checked the evidence for their receipts, followed swaps and bridges, and matched **51 Ethereum transfers** from those addresses to **44 corresponding holding addresses**. Payout, bridge, and holding totals describe successive stages. Adding them would count the same value more than once. All event times are UTC.

## Where the withdrawals originated

| Network | Recipients | Token transfer events | Distinct transactions | USDC | cbBTC |
|---|---:|---:|---:|---:|---:|
| Ethereum | 28 | 219 | 37 | 72,805,696.399 | 88.293 |
| Base | 11 | 35 | 30 | 4,299,690.082 | 13.689 |
| Arbitrum One | 7 | 23 | 23 | 2,731,648.094 | 13.539 |
| OP Mainnet | 5 | 11 | 11 | 1,940,858.718 | 0 |
| **Four networks** | **44 unique** | **288** | **101** | **81,777,893.293** | **115.521** |

I checked the token contract, event sender, recipient, raw integer amount, and log index. The 07:45:49–10:01:13 window covers the first and last published payouts. Ethereum’s first transaction illustrates why the log index matters. It contained ten cohort USDC payments totaling 3,857,931.203 USDC. Wallet 10 received 389,714.284 USDC at log 42. Wallet 7 received 393,868.555 USDC at log 48 in the same transaction. [Withdrawal register](data/withdrawals.csv) · [Ethereum batch receipt](https://etherscan.io/tx/0xcca43be7d45432820178a8410cc19e230ef0a898e0531bab0b6e0739cb6e80df#eventlog) · [USDC contract list](https://developers.circle.com/stablecoins/usdc-contract-addresses) · [cbBTC contract list](https://www.coinbase.com/campaigns/wrapped-assets)

**One sender accounts for the material attribution uncertainty.** A Base contract ending in `7d59b4` supplied 1,191,593.155 USDC in 13 events. It shares a contract deployer with a publicly Coinbase-labeled Base sender and exhibits the same pattern of payouts. I included those events as a Coinbase-associated candidate. Addresses with explicit public Coinbase labels account for the other **80,586,300.138 USDC** and **all 115.521 cbBTC**. Address labels and a common deployer do not identify the customer who requested a withdrawal. [Sender register and attribution sources](data/payout-senders.csv) · [Labeled sender creation](https://basescan.org/tx/0x91f728a83b784cdec0608044427c787a35bbe08dff92c163af66f06c35a15a84) · [Candidate sender creation](https://basescan.org/tx/0xbecfbe92f918d26762937d60c2c24f86a8115e1e6d16b12cd9532fed44b4c854)

## Two Ethereum swaps omitted from the initial walkthrough

| Payout wallet | Incident-window USDC receipts | Older USDC used in swaps | Additional execution I traced | Transfer to holding wallet |
|---|---:|---:|---|---|
| 7 | 3,502,392.349 | 2,045.715 | At 09:57:47, 3,913.918 USDC bought 3,910.004082 DAI through an OKX Labs DEX router. | At 12:09:23, 3,504,434.131567199767145135 DAI to `0x7f96…f303`. |
| 8 | 3,513,435.744 | 1,899.679 | At 09:46:47, 3,947.229 USDC bought 2.46399721408295486 ETH through an OKX Labs DEX router. | At 11:23:23, 2,218.625619622632445224 ETH to `0x72a6…3cc9`. |

Wallet 7’s first CoW trade returned 3,500,524.127485199767145135 DAI. Adding the second swap accounts for **every unit** of DAI sent to its holding address. Wallet 8’s two CoW fills and one router fill account for 2,218.625044050347971110 ETH. The holding transfer exceeded those three receipts by 0.000575572284474114 ETH before gas. The router evidence establishes a swap. It supplies no evidence of a deposit to an OKX customer account. Three pre-incident receipts on each wallet account for the extra USDC spent. [Execution ledger](data/ethereum-swaps-and-payouts.csv) · [Earlier funding events](data/earlier-usdc.csv) · [Wallet 7 router receipt](https://etherscan.io/tx/0x272b8770c48cf38ca8e6ac6cf64bab113cebbb156e96e7eaa3f9b4cf10d59eb8) · [Wallet 8 router receipt](https://etherscan.io/tx/0xcfc46be3e0d345dca3be6bbca3b3a8750f48a63e96f52e1a6a4cd3bb7b01bf3f)

## Cross-chain routes into Ethereum

I checked both endpoints of the 25 larger published routes. Their source transactions moved **9,014,447.387448 USDC and 851.510177361115136926 ETH**. The Ethereum recipients collected **6,518.817711759780331415 ETH**. The bridge register records the immediate sender and recipient at each end, the source token log or native value, and the Ethereum internal call or transaction that actually credited the wallet. [Major bridge register](data/major-bridges.csv)

| Service | Routes | Evidence connecting the two chains |
|---|---:|---|
| Relay | 8 | Each Ethereum receipt links the originating transaction. The internal ETH payment identifies the receiving wallet. |
| Mayan | 5 | Completed Swift or Fast MCTP records identify both hashes. Wallet 37’s fill took 11 minutes 59 seconds. |
| Across | 3 | Each published Base hash funded the same intermediate contract. A separate deposit 2–6 seconds later is the transaction Across matches to the Ethereum fill. All three deposit hashes are in the register. |
| HiFiSwap | 9 | Each Ethereum payout came from the labeled HiFiSwap bridge and reached the listed wallet. Address, amount, and timing support each proposed pairing. An order identifier tying a specific deposit to a fill remains outstanding. Three payouts landed in the same Ethereum block at 09:13:11. |

The same service can settle several orders together. For an Across trace, searching only the user’s first hash can miss the protocol deposit. For a HiFiSwap trace, the time of the Ethereum payout alone cannot distinguish several source deposits. [Mayan wallet 37 order](https://explorer.mayan.finance/tx/0x6881206630f07f317ea35048c8ad0160fea688d0065b3c325ff749e718b63dec) · [Across wallet 2 deposit and fill](https://app.across.to/api/deposit/status?depositTxnRef=0x6f5cd4a60b64d0a076b864cffbfae09bfd5e6575b636e3f15b96d7f3172e6bcb)

### Smaller routes and pre-existing funds

I also traced **23 smaller routes across 21 payout addresses**. They delivered another **4.366057701314349657 ETH**. Ten Relay receipts and three protocol orders connect the two sides directly. Ten HiFiSwap matches remain inferences. Across both registers, that makes **29 corroborated cross-chain links and 19 inferred links**. Both endpoints are documented for all 48. [Small bridge register](data/small-bridges.csv)

Wallet 36 shows why a bridge payment to a cohort wallet can overstate incident proceeds. The wallet received the large withdrawal on Arbitrum, but it also bridged **233.244 USDC from Optimism**. Three Optimism receipts on December 4, 11, and 15 total exactly that amount. Across filled the order with **0.145756112515333014 ETH** on Ethereum. I kept the fill in the movement history and excluded those older funds from the December 25 withdrawal total. [Dec 4 receipt](https://optimistic.etherscan.io/tx/0xf52f852a6a82cc06e8d97aff227af1040d2c7699aed282d6336fc8fec499ceae) · [Dec 11 receipt](https://optimistic.etherscan.io/tx/0x1a257de19c0b8431da17009facd935dddbbdd4616d97ee259a8814a6497960aa) · [Dec 15 receipt](https://optimistic.etherscan.io/tx/0x7870f0ecc9a629b8181f5541e1ff7224dee4ea45fcb111b4a0f3ce53aedb1c05) · [Across order](https://app.across.to/api/deposit/status?depositTxnRef=0xf8299671e15ebaf9bcf37b90f27d324c9f0e87c431f14e86f7b38605e1fe2b6c)

### Wallet 40 · Two routes, one holding transfer

```mermaid
flowchart TD
    A["Five earlier USDC receipts"] --> R["Relay deposit on Arbitrum"]
    B["Two morning Coinbase receipts"] --> R
    C["Later Coinbase receipt"] --> H["HiFiSwap deposit on Arbitrum"]
    R -->|explorer-linked fill| E["Wallet 40 on Ethereum"]
    H -. inferred fill .-> E
    E -->|242.876394 ETH| W["Holding wallet 40"]
```

| UTC | Arbitrum or Ethereum event | What it accounts for |
|---|---|---|
| Before Dec 25 | Five earlier Arbitrum receipts | 2,102.596 USDC carried into the day. |
| 07:46:14 and 07:50:46 | Coinbase-labeled wallets 46 and 88 paid 381,245.205 and 3,812.451 USDC. | **385,057.656 USDC** available from same-day receipts before Relay. |
| 08:48:49 → 08:48:59 | 387,160.252 USDC entered Relay. Its Ethereum router paid 242.852552833027686220 ETH to the same address. | The main bridge deposit reconciles exactly to the earlier balance plus the first two receipts. |
| 10:01:03 → 10:03:23 | Coinbase 88 paid another 38.124 USDC. At 10:03:10 the wallet sent it to a labeled HiFiSwap address. Thirteen seconds later the labeled Ethereum bridge paid the wallet 0.023844772623140283 ETH. | Both transfers are verified. Matching recipient, service, timing, and value support the cross-chain pairing. |
| 12:19:59 | Wallet 40 sent 242.876394251728415503 ETH to `0x835C7e09F9e0262534dc8F3E3045bbBffd254795`. | The two ETH receipts cover the holding transfer and the 0.000002615433723 ETH fee, with 0.000000738488688 ETH left from those receipts. |

The same-day Coinbase receipts total **385,095.780 USDC**. Only the first 385,057.656 USDC could have entered the main Relay transfer. Assigning the full daily amount to that transfer would allocate funds that arrived more than an hour later. [Wallet 40 evidence extract](evidence/wallet-40.json) · [Relay input](https://arbiscan.io/tx/0x1a9575942d193ff6961828bde6e7374e499ede9afbf159fbb496fb7370ba1f76) · [Relay fill](https://etherscan.io/tx/0xf43750ffafc63a624784746fd4027f733d38523d1f8f8839a2725cf6d7ac1bac) · [Small Arbitrum send](https://arbiscan.io/tx/0x2efa631bc08185ffb72a938790764b54d835707020538e8fdb71d27674518b16) · [Small ETH payout](https://etherscan.io/tx/0x58d2dccf36f76ab2e633e561fa61e20bf71253bffc92e91dc8282e811d302d2c) · [Holding transfer](https://etherscan.io/tx/0xc64d0d5cf7af474570635f57677f201dba4a025c73e936c118649c7afcc28300)

## What reached the holding addresses

From 11:07:23 through 12:39:35, the 44 payout wallets sent **43,434.687304425591528426 ETH** and **18,682,075.025806406061323733 DAI** directly to their corresponding holding wallets. I matched the full address at each end of 45 native transfers and six DAI events. All 44 received native ETH. Five DAI-dominant wallets received small ETH transfers totaling 0.016108091646750418 ETH. Wallet 23 received substantial amounts of both assets. Wallet 27 received its ETH in two transactions 36 seconds apart. The exact totals are receipts from paired senders. A wallet balance may also include unrelated deposits. [Holding transfers with hashes and raw amounts](data/holding-transfers.csv) · [44 address pairs and published display balances](data/wallet-pairs.csv)

**A real token can still create a false lead.** At 12:34:59 a look-alike sender transferred 0.0003501842740181 genuine DAI to holding wallet 22, one minute after its paired payout. The sender shared the genuine wallet’s first and last characters, but its full address differed. Wallet 7 presented the opposite problem. A different contract emitted a look-alike transfer 24 seconds after the genuine DAI movement. Checking both the full sender address and the canonical DAI contract excluded both events. [Wallet 22 dust event](https://etherscan.io/tx/0x4f1be88529d98353a79590041051c7dec731384f7304bb52b4d20f71607d7148#eventlog) · [Wallet 7 look-alike event](https://etherscan.io/tx/0xf497877f3943b833c6908b1ee687712a846642d088a5cc4795b0dc1c74e8274b)

### Activity through 9:59:59 p.m. Eastern, December 25

At Ethereum block **26,711,704** (December 26, 02:59:59 UTC), every holding address had a transaction nonce of **zero**. I also checked indexed transactions, internal ETH movements, and canonical DAI transfer events. Those records showed **no outgoing ETH or DAI** from any of the 44 holding addresses through that block. A nonce measures transactions initiated by an address, so I checked the DAI events separately for token movements a third party could initiate. The time is an explicit cutoff for this finding. [Per-wallet checks and block-tagged queries](data/holding-activity.csv) · [Cutoff block](https://eth.blockscout.com/block/26711704)

Historical ETH and canonical DAI balance queries at the same block give the following reconciliation. All 44 addresses held ETH and six held DAI. The differences are third-party receipts outside the 44 paired funding relationships. [Per-address historical balances](data/holding-activity.csv) · [Routescan account queries](https://docs.routescan.io/api/etherscan/accounts) · [Routescan token queries](https://docs.routescan.io/api/etherscan/tokens)

| Asset | Direct receipts from paired wallets | Other receipts | Balance at block 26,711,704 |
|---|---:|---:|---:|
| ETH | 43,434.687304425591528426 | 0.000003552901965798 | 43,434.687307978493494224 |
| DAI | 18,682,075.025806406061323733 | 0.000350184274018100 | 18,682,075.026156590335341833 |

## Source scope and follow-up

FlashyWinter supplied the numbered pairs and initial bridge leads. PublicAML independently reported the cohort balance at 20:50 UTC. StalkChain’s earlier review examined 27 Ethereum addresses published by MLM and found 214 payouts to 26 of them. Its count belongs to that narrower address list. The 288-event register here covers the four-chain withdrawal window and applies the sender attribution documented above. In the published balance columns, a blank means the original source did not list a figure for that asset. [FlashyWinter](https://medium.com/@flasywinter/coinbase-hack-analysis-of-87-5m-withdrawn-funds-10ccb81c3db7) · [PublicAML](https://publicaml.org/coinbase-exploit/) · [StalkChain](https://stalkchain.com/news/coinbase-christmas-day-platform-bug-86m-withdrawal)

The largest outstanding factual question is which withdrawal requests Coinbase tied to the theft. Exchange-side records keyed to network, transaction hash, asset, amount, and destination could resolve that question and the inferred Base sender. HiFiSwap order or settlement identifiers could resolve the remaining deposit-to-fill matches. The public records establish the transfers at each endpoint. Nineteen HiFiSwap pairings remain inferred. Wallet control and the corporate loss remain open.

To check the published arithmetic offline, run `python3 verify.py` from this directory. The verifier checks units, event identities, wallet pairs and route totals against the included records. The explorer and bridge links in the registers allow independent checks against the underlying evidence.
