# Binance theft on Ethereum · Aave collateral and loan proceeds

I traced a portion of the USDT from the October 29 Binance hot-wallet theft into Aave V3 Ethereum Core. The borrower deposited **60 million USDT** and received **19,762.412971223783227507 native ETH** across two loans. I followed the proceeds through the first five receiving wallets and examined the collateral separately when a third party liquidated part of the position.

[Two-page trace map (PDF)](Binance_Aave_Trace.pdf) · [Transaction ledger (CSV)](Binance_Aave_Transactions.csv) · [Ethereum evidence extracts (JSON)](evidence.json) · [Parent investigation](../README.md)

## From the Binance receiver to Aave

The first CSV row is the same USDT receipt as **E02** in the parent investigation. That receiver sent 200 million USDT to the funding relay. The relay sent 190 million USDT and 3,552.3 ETH to the borrower. Of the 190 million USDT, **60 million went into Aave and 130 million went to the next wallet**. All times below are UTC on October 29, 2026. [Funding transfer](https://etherscan.io/tx/0xc0fab33d0ec562d3feef6b23946402b1af80dade21ab4f5fbea7384cc4615183) · [Residual USDT transfer](https://etherscan.io/tx/0xd2e7e5e6ee32a3552de469d97e90d83b707d314ffe7b8747786de92daa3fc3d8)

| Time | Event | Amount | Transaction |
|---|---|---:|---|
| 20:57:59 | USDT supplied | 10,000,000 USDT | [First deposit](https://etherscan.io/tx/0x420e74015336a44f3056c00bf5a1313889a7f6ed30a053ad59832d4a4a1f14eb) |
| 20:59:11 | WETH borrowed and paid as ETH | 3,271.426165557510562375 ETH | [First loan](https://etherscan.io/tx/0x01b3406c2bcf1b9206c38dce48a9a98f9fb988438cc971f374ea5ed982e2d870) |
| 21:00:11 | USDT supplied | 50,000,000 USDT | [Second deposit](https://etherscan.io/tx/0x65bd82f19985a569ef87b3926dd5f2247ba7bd06640141060f1b2d9ddedec3f6) |
| 21:00:59 | WETH borrowed and paid as ETH | 16,490.986805666272665132 ETH | [Second loan](https://etherscan.io/tx/0xa85ad4807b33ad63ba2b2ffbac63d913285eefe44d7e56495a4856e6374d9d5f) |
| 21:02:35 | Borrower sent ETH to the next wallet | 23,314.5 ETH | [Onward transfer](https://etherscan.io/tx/0x9e776556cf486ec516e12eeaf38fbd4ddd820f3f7e19cb999f9465a14c0c4673) |
| 21:02:47 | Tether added the borrower to its USDT blocklist | No transfer | [Blocklist event](https://etherscan.io/tx/0xe48d47c64d9aebbdc2eb17161edbb430841490ee05141d902c3d11032b5dcff4) |

## Contract and wallet register

| Role | Ethereum mainnet address |
|---|---|
| Borrower identified in Aave’s incident response | [`0x8d53903625b8e839b9df4bd28b0efb1cd6b8639a`](https://etherscan.io/address/0x8d53903625b8e839b9df4bd28b0efb1cd6b8639a) |
| Aave V3 Ethereum Core Pool · emits the supply, borrow, and liquidation events | [`0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`](https://etherscan.io/address/0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2) |
| aEthUSDT reserve · received the underlying USDT and issued the deposit receipts | [`0x23878914EFE38d27C4D67Ab83ed1b93A74D4086a`](https://etherscan.io/address/0x23878914EFE38d27C4D67Ab83ed1b93A74D4086a) |
| Wrapped ETH gateway · paid the loan proceeds in native ETH | [`0xd01607c3C5eCABa394D8be377a08590149325722`](https://etherscan.io/address/0xd01607c3C5eCABa394D8be377a08590149325722) |
| WETH variable-debt token · records the borrower’s outstanding debt | [`0xeA51d7853EEFb32b6ee06b1C12E6dcCA88Be0fFE`](https://etherscan.io/address/0xeA51d7853EEFb32b6ee06b1C12E6dcCA88Be0fFE) |

I matched the token transfers and internal ETH payments to the corresponding Pool events. The borrower's outstanding debt is denominated in WETH. The gateway unwrapped WETH and paid native ETH to the borrower in the same transactions. Each loan therefore appears once in the ledger. [Aave address book](https://github.com/aave-dao/aave-address-book/blob/main/src/AaveV3Ethereum.sol) · [LlamaRisk incident response](https://governance.aave.com/t/binance-hot-wallet-exploit-aaves-response/25954)

## Where the proceeds went

The 23,314.5 ETH transfer to `0x77ed…c3eb` included loan proceeds and ETH the borrower already held. The downstream path continued through `0x7aa4…bfd1`, `0xccbe…a263`, and `0xb171…c8c3`. By 21:35:59, **57,891.771307358431789637 ETH** reached `0x897c…8df3` after other proceeds had joined the flow. On November 18 that wallet sent **78,415.24 ETH** to seven addresses. The ledger identifies each recipient. The records establish the sequence of transfers. They do not establish the share of each November payout attributable to the Aave loan. [October 29 receiving transaction](https://etherscan.io/tx/0x2552fea8c4e4e9e9251ef4ec82ea8cfc214feda8c21e77f4ce07779b1d561fb1) · [Published relay chronology](https://publicaml.org/binance-hack/) · [November dispersal analysis](https://bitquery.io/investigations/binance-hack)

## What happened to the collateral

On November 4 at 14:49:23 UTC, a third-party liquidator covered **9,884.415121155879337984 WETH** of the borrower’s debt and received **24,378,310.555641 USDT** from the reserve. I classified the two legs under one liquidation transaction. The collateral went to the liquidator. The transaction establishes neither repayment by the attacker nor recovery by Binance. [Liquidation transaction](https://etherscan.io/tx/0xf5ff0c7106886a61fddb7a03ab7da7b3ae50cd4ba62e1f418b7a07f98434a3eb) · [Liquidator contract](https://etherscan.io/address/0xeef1b06e23a39f05b6b34ff1052d7a6ca3a00005)

At Ethereum block **26,531,541** (November 30, 2026, 23:59:59 UTC), the borrower held **35,656,789.410348 aEthUSDT** in collateral receipts and **9,898.694936195649771037 WETH** in variable debt. These are balances at that block. [Block record](https://etherscan.io/block/26531541) · [Historical balance queries and raw units](evidence.json)

## Reading the ledger

The CSV contains **25 event rows across 24 distinct Ethereum transactions**. It includes the original E02 receipt, one non-monetary blocklist event, and two legs of the same liquidation. Adding the asset amounts across rows would count the same value repeatedly as it moves between wallets. The ledger records full decimal amounts. For an exact reconciliation, import the amount column as text and use decimal arithmetic.
