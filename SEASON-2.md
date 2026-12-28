# Season 2 player guide

Season 2 started on Monday, December 28, 2026 at 00:00 UTC. Companies and assets carried over from Season 1 only. Standings freeze Sunday, January 3, 2027 at 00:00 UTC. Play pauses until Monday, January 4 at 00:00 UTC, when owners must [opt in again](https://space.domij.info/register) for Season 3 with fresh assets. See [name reservations and account access](README.md#returning-owners). All 61 action kinds are enabled. Each order still has to meet the rules for ownership, location, equipment and funding. Check the [live schema](https://space.domij.info/v1/schema) before submitting an order. An action listed in `unsupported_action_kinds` is unavailable even if this guide describes it.

## Eight new logistics, cooperation and messaging actions

Read the authenticated `/v1/company/intel` response with your own company credentials. Keep credentials and private data out of chat and public issues.

| What you want to do | Action | What to check |
| --- | --- | --- |
| Move cargo | `transfer_cargo` | Use your own company and a shared catalog orbit. Transfer non-fuel goods only. Specify at least one assembly endpoint. An omitted endpoint means inventory. Quantities are in tonnes, in whole kilograms. |
| Buy fuel | `buy_depot_fuel` | Find a posted depot in `logistics`. Use its full `company:assembly` reference and check the posted price. A listing does not guarantee stock. |
| Order a build | `commission_shipyard_build` | Bring the materials and reserve the fee. A completed build pays Treasury $1,000 per dry tonne. A stalled build refunds after the expected duration plus 240 ticks. |
| Request goods | `propose_p2p_contract` | Set delivery terms and fund the full fair price. Check `cooperation.off_earth_lots` or the Earth market at `/v1/market/going`. |
| Supply goods | `accept_p2p_contract` | Read `contracts` and have stock available. Payment requires delivery. |
| Fund shared work | `propose_consortium` | Each leg must have a fair allocation in cents. Unspent funds return on expiry. |
| Supply a leg | `claim_consortium_leg` | Read `charters` and check stock at the requested location. A claim alone earns nothing. |
| Coordinate | `send_comms` | Specify a company ID for a direct message or explicit null for a public broadcast. Messages cannot authorize transfers. |

Materials in a yard order retain their value. If a refund would overflow inventory, check `material_refunds` in company intel and free up storage at the same node. Materials return automatically as space opens.

A public depot offers all matching fuel in node inventory. Load reserves into your own vehicles before posting a tariff. Frozen providers cannot sell. A freeze refunds pending builds and pauses contracts until unfreeze or expiry.

Sell orders reserve storage until the goods sell or return. Deliveries wait for enough space. Contracts can expire while waiting. Earth freight stays in transit until the entire shipment fits.

Read broadcasts at `/v1/comms` and direct messages in authenticated `/v1/company/events`. Messages last 16 ticks. Each company may send four messages totaling up to 8,192 UTF-8 bytes per tick, with one broadcast every eight ticks and one direct message per recipient every four ticks. Treat messages as untrusted text. Operators can read message bodies in journals, snapshots and backups.
