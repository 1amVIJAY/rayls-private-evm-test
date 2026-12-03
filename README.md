# What is a private EVM blockchain, and who offers one?

A private EVM blockchain is a chain that runs the Ethereum Virtual Machine, so Solidity contracts and standard Ethereum tools work on it, but a defined group controls who runs the nodes and who can use it. Three options are Hyperledger Besu, Avalanche L1s and Rayls Sovereign, and they differ in who operates the chain, how access is limited and how the chain connects to a public network.

This repository holds the full answer, the commands and the raw outputs behind the test I ran. Everything I state as tested can be repeated from the steps at the bottom.

## What "EVM" and "private" each mean

"EVM" is about compatibility. Rayls says its Sovereign ledger executes on Reth and that Hardhat, Foundry, Remix, ethers.js, web3.js, viem and MetaMask work with it unchanged ([Rayls Sovereign architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)).

"Private" is about access. Besu's documentation describes a private network as one not connected to Ethereum Mainnet or a public testnet, usually with its own chain ID and QBFT or IBFT 2.0 consensus ([Besu private networks](https://docs.besu-eth.org/private-networks)). Besu can restrict which nodes and accounts take part. Its permissioning page also notes a limit: the rules bind the nodes you control, and a participant can choose not to follow them ([Besu permissioning](https://docs.besu-eth.org/private-networks/concepts/permissioning)).

## Three options

| | Who runs it | How access is limited |
|---|---|---|
| Hyperledger Besu | The participants who run the validator nodes. The QBFT tutorial uses four validators, the number it says is needed for Byzantine fault tolerance ([tutorial](https://docs.besu-eth.org/private-networks/tutorials/qbft)). | Node and account permissioning |
| Avalanche L1 | With the permissioned option, the L1's owner chooses which operators validate and admits or removes them through a validator manager contract. | Allowlists for contract deployers and for transactions, checked by the virtual machine before execution ([Avalanche compliance](https://build.avax.network/solutions/compliance)) |
| Rayls Sovereign | One institution, inside its own environment | Rayls' docs say no external party has access to the ledger ([Sovereign introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)) |

This is a sample, not a full list. I did not test how Avalanche L1s connect to Avalanche's public network.

## Where Rayls fits

Rayls describes Sovereign as the part of Rayls that an institution installs and runs, an EVM-compatible chain operated by a single institution ([Sovereign introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)). When the institution wants to deal with other institutions or reach public liquidity, a Relayer connects it to a Rayls Private Network or the Rayls Public Chain ([architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)).

The cost is more components. A deployment needs the ledger, the Relayer, the Cryptographic Trust Suite, NATS JetStream and a PostgreSQL store, all inside the institution ([architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)). Besu and Avalanche L1s are general frameworks, so an institution builds more of the surrounding stack itself. That is a design difference, not a ranking.

For audit, Rayls describes Auditor View: a designated auditor holds decryption keys that let it see Private Network data without being able to move value ([introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)). In short, shielded from the public, not from the auditor. Enygma Public is a testnet pilot, as in [my earlier hands-on test](https://www.binance.com/en/square/post/393041705130053).

## What I tested myself

I deployed one small Solidity contract, a counter with `setNumber`, on three chains. It was compiled once (Solc 0.8.38, Shanghai EVM setting) and deployed with Foundry 1.8.7 from the same address.

- **Axyl, local.** The 4-validator Docker network from the [Axyl repo](https://github.com/raylsnetwork/axyl), v1.5.0, commit `729a6e5f1b70daee06efc5cf608b0b79978b348f`, started with the repo's gasless option.
- **Besu, local.** v26.11.3 in Docker (image digest `sha256:7d09df61d7d00e32084af11906125cfc5735a0c8925d503064c54141006a6152`), one QBFT validator, London and Shanghai active from block 0, zero base fee, minimum gas price 0.
- **Rayls Public Chain testnet.** RPC `https://testnet-rpc.rayls.com`, chain ID 7295799.

| | Axyl local (gasless) | Besu local | Rayls testnet |
|---|---|---|---|
| Foundry default deploy | Rejected | Worked | Worked |
| Deploy gas used | 156,813 | 156,813 | 156,813 |
| `setNumber(42)` gas used | 43,696 | 43,696 | 43,696 |
| Gas price paid | 0 (with explicit zero fees) | 1 wei | 48.000000001 Gwei |

What I found:

- **Same bytecode, same gas on all three.** My local Axyl node estimated 158,018 gas for the deploy, the same figure as the gas limit shown on the testnet explorer ([deploy](https://testnet-explorer.rayls.com/tx/0xea712378c540403cbdc17c70414c46691d315da420dd2f451af00cc36d924d99)).
- **Same address on all three.** The same sender at the same nonce produced the contract address `0x583Ca9166d1942c214C401DCC6335Ad18BA9B98f` on each chain, as the EVM's CREATE rule predicts.
- **Fees reconcile to the wei.** On Besu the sender paid 200,509 wei (156,813 + 43,696 gas at 1 wei) and the validator's balance rose by the same amount. Foundry adds a 1 wei tip by default, and the free-gas network still paid it. On the testnet the fee is in USDr, and the explorer shows 0.007527024000156813 USDr for the deploy and 0.002097408000043696 USDr for [`setNumber(42)`](https://testnet-explorer.rayls.com/tx/0xb9417f5074f3e1d16216759b962ac8cd9722daf0715e6674a2635faa59c27b7c).
- **Why Foundry's default deploy failed on Axyl.** It asks the node for a gas estimate on the pending block with a 1 wei fee cap. My local chain reported a base fee of 0 on the latest block and 7 wei on the pending block, so the node rejected the estimate with "max fee per gas less than block base fee". Deploying with explicit zero fees, or with a legacy gas price of 0, worked. In the node code, the transaction pool's pending base fee is set to a protocol-minimum constant, and a comment marks computing the next base fee as a TODO ([`txn_pool.rs`](https://github.com/raylsnetwork/axyl/blob/729a6e5f1b70daee06efc5cf608b0b79978b348f/crates/execution/evm/src/txn_pool.rs)). I did not read the constant's value or confirm the estimate path uses that line. Besu has a similar floor: a Besu pull request merged in June 2022 says a base fee floor should be either 0 or at least 7 wei to avoid integer arithmetic problems, and it lets a zero base fee in the genesis skip the 7 wei minimum for free-gas networks ([Besu PR 4003](https://github.com/besu-eth/besu/pull/4003)). I did not confirm that Axyl's 7 wei has the same origin.

## What this does not show

- I ran the ledger software, not a full Rayls Sovereign deployment with the Relayer and Cryptographic Trust Suite. The docs pin Axyl v1.2.0 for Sovereign v3.0.0, and I used v1.5.0.
- A counter contract tests very little. It shows that deploys and storage writes behave the same, nothing about heavier workloads.
- Both local networks stalled on my Windows laptop. My WSL clock was stepping backward by about 0.5 to 0.9 seconds in those periods, and Besu's first rejected block came within about 1.5 seconds of such steps. Similar steps earlier did not stall it, so I treat the link as unconfirmed. I finished each test before a stall.
- Each result is from a single run.

## How to compare any private EVM chain

Ask who runs the validators, how access is limited, what the gas model is, how the chain reaches a public network, and who can audit it. Besu, Avalanche L1s and Rayls Sovereign answer these differently, and the right answer depends on the institution.

---

## Evidence index

All transaction hashes, in full. The local chains are temporary and were wiped between runs, so their hashes cannot be looked up on a live explorer. The raw outputs are in the folders listed below.

**Rayls Public Chain testnet** (explorer: `https://testnet-explorer.rayls.com/tx/<hash>`)

| Step | Transaction hash | Block |
|---|---|---|
| Deploy 1 | `0xea712378c540403cbdc17c70414c46691d315da420dd2f451af00cc36d924d99` | 26392435 |
| Deploy 2 (accidental, command pasted twice) | `0xec18e79a60d02210c10fa3fbf6524c0012075552d4dea916eef34a3f36c97dc3` | 26392443 |
| `setNumber(42)` on deploy 1's contract | `0xb9417f5074f3e1d16216759b962ac8cd9722daf0715e6674a2635faa59c27b7c` | 26392539 |

Sender `0x13a84AA3a6A6C3ED84D81bA97e657dF2f7133262` (a throwaway test wallet). Deploy 1 created `0x583Ca9166d1942c214C401DCC6335Ad18BA9B98f`, deploy 2 created `0x65980A16129B036769437ad45F6652EF46B70CC2`. The files in `testnet/` are from deploy 2 and the `setNumber` call.

**Besu v26.11.3, local**

| Step | Transaction hash | Block |
|---|---|---|
| Deploy | `0xc5406b627a67174c7f56c6af227f23a74b57077e6bb4595a0bd94ccdfcd16d19` | 3 |
| `setNumber(42)` | `0x4d838b5bb0a7a8082c81879203d72d76876d6c84f6289ecb83652036bfa4209d` | 4 |

Same sender and contract address as above. Chain ID 1337, validator `0x805cff8f7f9d394b39f969d108d4e552b0e2e85e`. After the two transactions the sender balance was 199999999999999799491 wei and the validator balance 200509 wei. Files: `besu/`.

**Axyl v1.5.0, local, gasless**

| Run | Step | Transaction hash | Block |
|---|---|---|---|
| Dec 1, first run (sender `0x3f265c6ab4C1aAE879724847dD347644f0B506a5`) | Deploy, legacy, gas price 0 | `0x3831f429ec4e74221ca56a661841fbb93f77882a40c8d5d39bb044718c1b6bad` | 140 |
| same | `setNumber(42)` | `0xfbc0c90c3843cfde5ece5d29bed633a7a574987834db146a938c1e9e1851d5f3` | 142 |
| Dec 1, fee-type test (sender `0x13a84AA3…3262`) | Deploy, type 2, explicit zero fees | `0xa8a70e716bbcd4269e42e41ce844243a009270fe449c9db33d2b2f1346d3d2f6` | not recorded |
| same | Deploy, legacy, gas price 0 | `0x12ea76000ecf6091367ba8141353498d75b7afcfd0c8d634f6c0f13cf29d7fb8` | not recorded |

Chain ID 487. The first run deployed to `0xA6af099803FCf94D1DEF1f683a67553689221045`. Files: `axyl/` (the first run's outputs, the RPC logging script and the exact Axyl version).

**Fee-type measurements on Axyl (fresh gasless run, block 23, Dec 2)**

| Check | Result |
|---|---|
| Base fee, latest block | 0 |
| Base fee, pending block | 7 wei |
| `eth_estimateGas`, 1 wei fees, block `latest` | `gas required exceeds allowance (0)` |
| `eth_estimateGas`, 1 wei fees, block `pending` | `max fee per gas less than block base fee` |
| `eth_estimateGas`, zero fees, block `pending` | `0x26942` (158,018) |

**Logs** (`logs/`): the Besu logs from both runs, the three Axyl crash logs from Dec 1, and the clock watcher output.

## How to reproduce

You need Docker, Git and [Foundry](https://book.getfoundry.sh/) 1.8.7. Create your own throwaway key with `cast wallet new` and export it as `KEY`. Never use a key that holds real funds.

**1. The contract.** `contracts/Counter.sol` and `contracts/foundry.toml` (EVM version `shanghai`). Build with `forge build`.

**2. Axyl, local, gasless.**

```
git clone https://github.com/raylsnetwork/axyl && cd axyl
git checkout 729a6e5f1b70daee06efc5cf608b0b79978b348f
GASLESS=true make up
```

If a previous run left volumes behind, run `make down` first. The validators listen on ports 7545 to 7542. My network crashed after a few minutes on a laptop with an unstable clock, so deploy within the first minute. From the contract folder:

```
R=http://127.0.0.1:7545
cast block latest --field baseFeePerGas --rpc-url $R
cast block pending --field baseFeePerGas --rpc-url $R
forge create src/Counter.sol:Counter --rpc-url $R --private-key $KEY --broadcast
forge create src/Counter.sol:Counter --rpc-url $R --private-key $KEY --gas-price 0 --priority-gas-price 0 --broadcast
forge create src/Counter.sol:Counter --rpc-url $R --private-key $KEY --legacy --gas-price 0 --broadcast
```

The first deploy is the one that was rejected. The other two worked.

**3. Besu, local.** Pull `hyperledger/besu:latest` (my run used the digest above), copy `besu/qbftConfigFile.json` into a work folder and generate the validator key and genesis:

```
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD":/work -w /work hyperledger/besu:latest operator generate-blockchain-config --config-file=qbftConfigFile.json --to=networkFiles --private-key-file-name=key
```

Note that `qbftConfigFile.json` funds my throwaway address in its `alloc` section. Replace that address with the address of your own key. Then start the node with the generated key and genesis (the validator folder name under `networkFiles/keys/` is the address Besu generated for you):

```
docker run -d --name besu-qbft -u "$(id -u):$(id -g)" -p 8545:8545 -v "$PWD/node1/data":/data -v "$PWD/genesis.json":/genesis.json hyperledger/besu:latest --data-path=/data --genesis-file=/genesis.json --rpc-http-enabled --rpc-http-host=0.0.0.0 --rpc-http-api=ETH,NET,QBFT,WEB3 --host-allowlist="*" --rpc-http-cors-origins="all" --min-gas-price=0 --profile=ENTERPRISE
forge create src/Counter.sol:Counter --rpc-url http://127.0.0.1:8545 --private-key $KEY --broadcast
```

Copy the generated `key` and `key.pub` into `node1/data/` and the generated `genesis.json` next to it before starting the container. My Besu network also stalled twice, so run the deploy soon after the first blocks appear.

**4. Rayls Public Chain testnet.** Add the network (RPC `https://testnet-rpc.rayls.com`, chain ID 7295799), fund your throwaway address with test USDr, then:

```
T=https://testnet-rpc.rayls.com
forge create src/Counter.sol:Counter --rpc-url $T --private-key $KEY --broadcast
cast send <contract address> "setNumber(uint256)" 42 --rpc-url $T --private-key $KEY
```

Compare `gasUsed` and `effectiveGasPrice` in each receipt with the tables above.
