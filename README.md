# What is a private EVM blockchain, and who offers one?

A private EVM blockchain is a chain that runs the Ethereum Virtual Machine, so Solidity contracts and standard Ethereum tools work on it, but a defined group controls who runs the nodes and who can use it. Three private EVM options are Hyperledger Besu, Avalanche L1s and Rayls Sovereign, and they differ in who operates the chain, how access is limited and how the chain connects to a public network.

I read the docs quoted here between 1 and 5 December 2026 and ran all tests on 1 and 2 December 2026. As of 5 December 2026, [Axyl issue #465](https://github.com/raylsnetwork/axyl/issues/465) is open and has no replies, and my comment on [Axyl issue #403](https://github.com/raylsnetwork/axyl/issues/403) is posted.

## What "EVM" and "private" each mean

"EVM" is about compatibility. Rayls says its Sovereign ledger executes on Reth and that Hardhat, Foundry, Remix, ethers.js, web3.js, viem and MetaMask work with it unchanged ([Rayls Sovereign architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)).

"Private" is about access. Besu's documentation describes a private network as one not connected to Ethereum Mainnet or a public testnet, usually with its own chain ID and QBFT or IBFT 2.0 consensus ([Besu private networks](https://docs.besu-eth.org/private-networks)). Besu can restrict which nodes and accounts take part. Its permissioning page also notes a limit: the rules bind the nodes you control, and a participant can choose not to follow them ([Besu permissioning](https://docs.besu-eth.org/private-networks/concepts/permissioning)).

## Three private EVM options

### Hyperledger Besu
- Who runs it: the participants who run the validator nodes. The QBFT tutorial uses four validators, the number it says is needed for Byzantine fault tolerance ([Besu QBFT tutorial](https://docs.besu-eth.org/private-networks/tutorials/qbft)).
- How access is limited: node and account permissioning.

### Avalanche L1
- Who runs it: with the permissioned option, the L1's owner chooses which operators validate and admits or removes them through a validator manager contract ([Avalanche compliance](https://build.avax.network/solutions/compliance)).
- How access is limited: allowlists for contract deployers and for transactions, checked by the virtual machine before execution ([Avalanche compliance](https://build.avax.network/solutions/compliance)).

### Rayls Sovereign
- Who runs it: one institution, inside its own environment ([Rayls Sovereign introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)).
- How access is limited: Rayls' docs say no external party has access to the ledger ([Rayls Sovereign introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)).

This list is a sample.

## Where Rayls and Axyl fit

Rayls describes Sovereign as the part of Rayls that an institution installs and runs: an EVM-compatible chain operated by a single institution ([introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)). In the v3.0 stack its ledger is Axyl, which pairs Narwhal and Bullshark consensus with a Reth execution layer ([architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)). Rayls says Axyl launched on the Rayls Public Chain mainnet on 30 April 2026 and that Sovereign moved to it in July 2026 ([introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)). Rayls also states 15,000+ transactions per second with sub-second finality for Axyl ([introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)).

A Sovereign deployment includes the ledger, the Relayer, the Cryptographic Trust Suite, NATS JetStream and a PostgreSQL store, all run inside the institution ([architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)). When the institution wants to deal with other institutions or reach public liquidity, the Relayer connects it to a Rayls Private Network or the Rayls Public Chain ([architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)).

![Diagram of Rayls Sovereign: the ledger (Axyl), Cryptographic Trust Suite, NATS JetStream and PostgreSQL store sit inside the institution's environment and work with the Relayer, which exchanges messages with the Private Network Hub and the Rayls Public Chain](images/diagram_sovereign_boundary.png)

For audit, Rayls describes Auditor View: a designated auditor holds decryption keys that let it see Private Network data without being able to move value ([introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)). In short, shielded from the public, not from the auditor. For the exact scope of what the auditor can see, check docs.rayls.com. Enygma Public is a testnet pilot, as in [my earlier hands-on test](https://www.binance.com/en/square/post/393041705130053).

## What I tested myself

I deployed one small Solidity contract, a counter with `setNumber`, on three chains. I compiled it once (Solc 0.8.38, Shanghai EVM setting) and deployed it with Foundry 1.8.7 from the same address.

- Axyl, local. The 4-validator Docker network from the [Axyl repo](https://github.com/raylsnetwork/axyl), tag v1.5.0, commit `729a6e5f1b70daee06efc5cf608b0b79978b348f`, started with the repo's gasless option.
- Besu, local. v26.11.3 in Docker, one QBFT validator, London and Shanghai active from block 0, zero base fee, minimum gas price 0.
- Rayls Public Chain testnet. RPC `https://testnet-rpc.rayls.com`, chain ID 7295799.

| | Axyl local (gasless) | Besu local | Rayls testnet |
|---|---|---|---|
| Foundry default deploy | Rejected (works with explicit zero fees, issue #465) | Worked | Worked |
| Deploy gas used | 156,813 | 156,813 | 156,813 |
| `setNumber(42)` gas used | 43,696 | 43,696 | 43,696 |
| Gas price paid | 0 (with explicit zero fees) | 1 wei | 48.000000001 Gwei |

Full hashes for all three chains are in the evidence index of [my GitHub repo](https://github.com/1amVIJAY/rayls-private-evm-test).

![Rayls testnet explorer page for the deploy transaction 0xea712378..., status success, block 26392435, fee 0.007527024000156813 USDr, gas used 156,813](images/explorer_deploy.png)

![Rayls testnet explorer page for the setNumber(42) transaction 0xb9417f50..., status success, block 26392539, fee 0.002097408000043696 USDr, gas used 43,696](images/explorer_setnumber.png)

What I found:

- The gas was identical on all three chains. My local Axyl node estimated 158,018 gas for the deploy, the same figure as the gas limit shown on the testnet explorer ([deploy transaction](https://testnet-explorer.rayls.com/tx/0xea712378c540403cbdc17c70414c46691d315da420dd2f451af00cc36d924d99)).
- The contract address was also the same on each chain. The same sender at the same nonce gave `0x583Ca9166d1942c214C401DCC6335Ad18BA9B98f` every time, as the EVM's CREATE rule predicts.
- The Besu fees match the gas used to the wei. The sender paid 200,509 wei (156,813 + 43,696 gas at 1 wei) and the validator's balance rose by the same amount. Foundry adds a 1 wei tip by default, and the free-gas Besu network still paid it.
- The testnet fees are in USDr. The explorer shows 0.007527024000156813 USDr for the deploy and 0.002097408000043696 USDr for [`setNumber(42)`](https://testnet-explorer.rayls.com/tx/0xb9417f5074f3e1d16216759b962ac8cd9722daf0715e6674a2635faa59c27b7c).
- Foundry's default deploy failed on Axyl v1.5.0. It asks the Axyl node for a gas estimate on the pending block with a 1 wei fee cap. My local Axyl chain reported a base fee of 0 on the latest block and 7 wei on the pending block, so the node rejected the estimate with "max fee per gas less than block base fee". Deploying with explicit zero fees, or with a legacy gas price of 0, worked. I reported this as [Axyl issue #465](https://github.com/raylsnetwork/axyl/issues/465).
- The Axyl repo documents the 7 wei. The compose file for the local network already passes `--txpool.minimal-protocol-fee 0` ([compose file](https://github.com/raylsnetwork/axyl/blob/v1.5.0/etc/docker-network/compose.yaml)). The repo's gasless doc says that without this flag, Reth's pool requires a max fee of at least 7 wei ([gasless doc](https://github.com/raylsnetwork/axyl/blob/v1.5.0/doc/gasless-mode.md)).
- The Axyl code points the same way. In the Axyl node code, the transaction pool's pending base fee is set to a protocol-minimum constant, and a code comment lists computing the next base fee as a TODO ([txn_pool.rs](https://github.com/raylsnetwork/axyl/blob/v1.5.0/crates/execution/evm/src/txn_pool.rs)).
- Besu has a similar floor. A Besu pull request merged in June 2022 says a base fee floor should be either 0 or at least 7 wei to avoid integer arithmetic problems ([Besu PR 4003](https://github.com/besu-eth/besu/pull/4003)).

![Diagram: Foundry's default deploy sends a gas estimate request with a 1 wei fee cap on the pending block. The Axyl node reports base fee 0 for the latest block and 7 wei for the pending block and rejects it. With explicit zero fees the estimate returns 158,018 gas and the deploy works](images/diagram_fee_finding.png)

## Walkthrough: run a gasless local Axyl network and deploy a contract

You need Docker (on Windows, Docker Desktop with WSL integration turned on), Git and [Foundry](https://book.getfoundry.sh/) 1.8.7.

Step 1. Get the code at the version I used.

```
git clone https://github.com/raylsnetwork/axyl && cd axyl
git checkout v1.5.0
```

Step 2. Start the network. The repo's docker-network README says `make up` builds and starts four validators, `make down` removes the containers and volumes, and the validators listen on ports 7545 to 7542 ([docker-network README](https://github.com/raylsnetwork/axyl/blob/v1.5.0/etc/docker-network/README.md)). The `GASLESS` setting makes the chain zero-fee.

```
GASLESS=true make up
```

Step 3. Check that it is producing blocks. Run the first command twice, a few seconds apart. The number should rise. In my run the chain ID was 487, and the gas price and base fee were 0.

```
R=http://127.0.0.1:7545
cast block-number --rpc-url $R
cast chain-id --rpc-url $R
cast gas-price --rpc-url $R
```

Step 4. Deploy the contract. Get `Counter.sol` and `foundry.toml` from the [contracts folder](https://github.com/1amVIJAY/rayls-private-evm-test/tree/main/contracts) of my repo. Foundry reads sources from a `src` folder, so put `Counter.sol` in a folder named `src` next to `foundry.toml`. Create your own throwaway key with `cast wallet new` and export it as `KEY`. A gasless chain needs no funds. Use explicit zero fees:

```
forge create src/Counter.sol:Counter --rpc-url $R --private-key $KEY --gas-price 0 --priority-gas-price 0 --broadcast
```

Step 5. Test it. Replace `<address>` with the address from the deploy output. The last command should print 42.

```
cast send <address> "setNumber(uint256)" 42 --rpc-url $R --private-key $KEY --legacy --gas-price 0
cast call <address> "number()(uint256)" --rpc-url $R
```

### Troubleshooting

- `docker: command not found` in WSL. Docker Desktop is closed or WSL integration is off. Open Docker Desktop, wait until the engine runs, and check Settings, Resources, WSL integration.
- "genesis hash in the storage does not match the specified chainspec". Volumes from an earlier run are still there. Run `make down`, then `GASLESS=true make up` again.
- The default `forge create` is rejected. Use the explicit zero-fee command above. See [issue #465](https://github.com/raylsnetwork/axyl/issues/465).
- Validators exit with code 139 and an `OldTimestamp` panic. This is tracked in [Axyl issue #403](https://github.com/raylsnetwork/axyl/issues/403). On my Windows laptop with WSL 2, the clock stepped backward on its own, and I added my observations in [a comment](https://github.com/raylsnetwork/axyl/issues/403#issuecomment-7433076402). I restarted with `make down` and `make up`, and ran the deploy in the first minute.

## What this does not show

- I ran the Axyl ledger software, not a full Rayls Sovereign deployment with the Relayer and Cryptographic Trust Suite. The docs pin Axyl v1.2.0 for Sovereign v3.0.0, and I used v1.5.0.
- A counter contract tests very little. It shows that deploys and storage writes behave the same, nothing about heavier workloads.
- Both local networks stalled on my Windows laptop. My WSL clock was stepping backward by about 0.5 to 0.9 seconds in those periods, and Besu's first rejected block came within about 1.5 seconds of such steps. Similar steps earlier did not stall it, so I treat the link as unconfirmed. I finished each test before a stall.
- Each result is from a single run.
- Not tested or not confirmed: Axyl throughput (Rayls' 15,000+ TPS figure), how Avalanche L1s connect to Avalanche's public network, Axyl v1.5.1 to v1.5.3, whether the Axyl estimate path reads the pool's pending base fee constant, and whether Besu's 7 wei floor and Axyl's 7 wei share an origin.

## Sources

- Rayls: [Sovereign introduction](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign), [Sovereign architecture](https://docs.rayls.com/docs/rayls-sovereign-architecture)
- Besu: [private networks](https://docs.besu-eth.org/private-networks), [permissioning](https://docs.besu-eth.org/private-networks/concepts/permissioning), [QBFT tutorial](https://docs.besu-eth.org/private-networks/tutorials/qbft), [PR 4003](https://github.com/besu-eth/besu/pull/4003)
- Avalanche: [compliance](https://build.avax.network/solutions/compliance)
- Axyl: [repository](https://github.com/raylsnetwork/axyl), [gasless doc](https://github.com/raylsnetwork/axyl/blob/v1.5.0/doc/gasless-mode.md), [issue #465](https://github.com/raylsnetwork/axyl/issues/465), [issue #403](https://github.com/raylsnetwork/axyl/issues/403)
- My evidence: [GitHub repo with commands, versions, full hashes and raw logs](https://github.com/1amVIJAY/rayls-private-evm-test)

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

Image `hyperledger/besu:latest`, digest `sha256:7d09df61d7d00e32084af11906125cfc5735a0c8925d503064c54141006a6152`. Same sender and contract address as above. Chain ID 1337, validator `0x805cff8f7f9d394b39f969d108d4e552b0e2e85e`. After the two transactions the sender balance was 199999999999999799491 wei and the validator balance 200509 wei. Files: `besu/`.

**Axyl v1.5.0, local, gasless**

| Run | Step | Transaction hash | Block |
|---|---|---|---|
| Dec 1, first run (sender `0x3f265c6ab4C1aAE879724847dD347644f0B506a5`) | Deploy, legacy, gas price 0 | `0x3831f429ec4e74221ca56a661841fbb93f77882a40c8d5d39bb044718c1b6bad` | 140 |
| same | `setNumber(42)` | `0xfbc0c90c3843cfde5ece5d29bed633a7a574987834db146a938c1e9e1851d5f3` | 142 |
| Dec 1, fee-type test (sender `0x13a84AA3…3262`) | Deploy, type 2, explicit zero fees | `0xa8a70e716bbcd4269e42e41ce844243a009270fe449c9db33d2b2f1346d3d2f6` | not recorded |
| same | Deploy, legacy, gas price 0 | `0x12ea76000ecf6091367ba8141353498d75b7afcfd0c8d634f6c0f13cf29d7fb8` | not recorded |

Chain ID 487. The first run deployed to `0xA6af099803FCf94D1DEF1f683a67553689221045`. Files: `axyl/` (the first run's outputs, the RPC logging script and the exact Axyl version).

**Fee-type measurements on Axyl (fresh gasless run, block 23, Dec 2)**

Reported as [Axyl issue #465](https://github.com/raylsnetwork/axyl/issues/465).

| Check | Result |
|---|---|
| Base fee, latest block | 0 |
| Base fee, pending block | 7 wei |
| `eth_estimateGas`, 1 wei fees, block `latest` | `gas required exceeds allowance (0)` |
| `eth_estimateGas`, 1 wei fees, block `pending` | `max fee per gas less than block base fee` |
| `eth_estimateGas`, zero fees, block `pending` | `0x26942` (158,018) |

**Logs** (`logs/`): the Besu logs from both runs, the three Axyl crash logs from Dec 1, and the clock watcher output. The Axyl crash is tracked in [issue #403](https://github.com/raylsnetwork/axyl/issues/403); my comment is [here](https://github.com/raylsnetwork/axyl/issues/403#issuecomment-7433076402).

## How to reproduce

You need Docker, Git and [Foundry](https://book.getfoundry.sh/) 1.8.7. Create your own throwaway key with `cast wallet new` and export it as `KEY`. Never use a key that holds real funds.

**1. The contract.** `contracts/Counter.sol` and `contracts/foundry.toml` (EVM version `shanghai`). Foundry reads sources from a `src` folder, so in a new working folder run `mkdir -p src && cp <this repo>/contracts/Counter.sol src/ && cp <this repo>/contracts/foundry.toml .`, then `forge build`.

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

**3. Besu, local.** Pull `hyperledger/besu:latest` (my run used image digest `sha256:7d09df61d7d00e32084af11906125cfc5735a0c8925d503064c54141006a6152`), copy `besu/qbftConfigFile.json` into a work folder and generate the validator key and genesis:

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
