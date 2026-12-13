---
name: roblox-cross-server-party
description: Use when a Roblox project needs to teleport party members across Places, bring them into the same server, and handle saved data and full-server conditions. For implementing a recoverable cross-server party flow.
---

# Roblox Cross-Server Teleportation and Parties

## Trigger Conditions

- After forming a party, players need to travel from one Place to another.
- A group of players should be placed in the same target server whenever possible.
- The party needs to be sent to a reserved server.
- Teleports may fail and need a fallback or retry.
- Party information must be passed across servers, while preventing player data from being loaded concurrently or duplicated.
- The target server may be full, requiring players to queue and fill vacancies when they become available.

## Procedure

1. **Confirm the Place and server type**
   - Input: Source Place, target Place, target Experience, and party members.
   - Action: Confirm that the target `placeId` belongs to the expected Experience, and decide whether to use a public or reserved server.
   - Output: Target `placeId`, teleport strategy, and the `Player` list to teleport.
   - Checkpoint: Validate on the server that each member is still in the current server, and that the party member list contains no duplicate players.
   - If the target Place, Experience boundary, or permission configuration is unclear, consult the official documentation: TeleportService cross-Experience teleportation and permission requirements.

2. **Determine the party roster on the server**
   - Input: A player-initiated party teleport request.
   - Action: Read the confirmed party state on the server; do not accept an arbitrary member list submitted directly by the client as authoritative.
   - Output: The party member list confirmed by the server.
   - Checkpoint: The requester is authorized to initiate the teleport; members are still online; and the party state cannot be changed by another operation during teleport preparation.
   - If party state is maintained by multiple servers, consult the official documentation: MemoryStoreService queues and cross-server coordination.

3. **Create cross-server teleport credentials**
   - Input: The party confirmed by the server and the target Place.
   - Action: Use `HttpService:GenerateGUID(false)` to generate a unique `TransferToken` for this teleport.
   - Output: The `TransferToken` and the associated server-side teleport record.
   - Checkpoint: Create only one token per teleport batch; the client cannot specify or modify the token.
   - Store the token with the party identifier, target Place, creation time, and flow status in a location readable by the server.
   - If this record must be shared across servers, choose `DataStoreService` or `MemoryStoreService`, and consult the official documentation: Data store data lifecycles and use cases.
   - Do not treat the token as a player authentication credential; the receiving server must validate its status and associated information.

4. **Reserve the target server (for private instances)**
   - Input: Target `placeId`.
   - Action: The server calls `TeleportService:ReserveServerAsync(placeId)` to obtain a reserved server access code.
   - Output: `ReservedServerAccessCode` and any server identifier information returned by the service, if used.
   - Checkpoint: Make the call on the server; on failure, enter teleport failure handling and do not send the access code to an untrusted client.
   - Set the access code in `TeleportOptions.ReservedServerAccessCode` when teleporting.
   - To confirm access code reuse, validity, and server lifecycle, consult the official documentation: TeleportService reserved servers.

5. **Prepare teleport options**
   - Input: Target Place, `TransferToken`, and an optional reserved server access code.
   - Action: Create `TeleportOptions` and use `SetTeleportData()` to pass minimal teleport context, such as the token and flow version.
   - Output: The teleport options object.
   - Checkpoint: Do not put passwords, authentication keys, or authoritative saved data in `TeleportData`; clients can read teleport data, so the receiving server must still validate it using a server-side data source.
   - Set `ReservedServerAccessCode` only when a reserved server is needed.
   - Do not set unverified `TeleportOptions` properties yourself; when in doubt, consult the official documentation: TeleportOptions properties and teleport data.

6. **Teleport the entire party as one batch**
   - Input: Target `placeId`, the player list confirmed by the server, and `TeleportOptions`.
   - Action: The server calls `TeleportService:TeleportAsync(placeId, players, teleportOptions)`.
   - Output: The result of the party teleport request.
   - Checkpoint: Include the same party in a single `TeleportAsync` call to request that they enter the same target server.
   - This submits a teleport request as one batch; it does not guarantee that everyone will enter the same server. Handle failures according to platform behavior and target server capacity.
   - Do not call teleport separately for each party member and assume they will be assigned to the same server.

7. **Handle synchronous teleport errors**
   - Input: A `TeleportAsync` call.
   - Action: Use `pcall` to catch errors thrown during the call; record the target Place, party batch, error information, and a non-sensitive identifier for the token.
   - Output: A successfully initiated request or an error that the fallback flow can handle.
   - Checkpoint: On failure, update the teleport record status, release any unused party reservations, and show players a status they can retry.
   - Do not assume that players have entered the target server just because the call did not throw an error.

8. **Handle teleport initialization failure events**
   - Input: A player teleport initialization failure.
   - Action: The server listens to `TeleportService.TeleportInitFailed` and records the failure using the player, result, error information, target Place, and teleport options provided by the event.
   - Output: A player-level failure record and fallback decision.
   - Checkpoint: If the player is still in the current server, keep them able to continue playing or requeue; avoid immediately retrying the same failed event indefinitely.
   - If event parameters or available `TeleportResult` values change, consult the official documentation: TeleportInitFailed and TeleportResult.
   - Handle players who need to retry according to the party strategy; do not silently remove failed players from the party.

9. **Receive teleport context on the target server**
   - Input: A player joining the target server.
   - Action: The server reads `TeleportData` from `Player:GetJoinData()` and extracts the `TransferToken`.
   - Output: Teleport context pending validation.
   - Checkpoint: Reject missing, malformed, expired, or server-side-record-mismatched tokens.
   - For fields available through `GetJoinData()`, source Place information, and trust boundaries, consult the official documentation: Player:GetJoinData.
   - Do not treat data returned through the client interface as server validation results.

10. **Claim saved data using the token and session lock**
    - Input: A validated `TransferToken`, player identifier, and target server session identifier.
    - Action: Atomically check and update the player's session lock in shared data storage; only a target session that meets the teleport record and lock state requirements may claim the saved data.
    - Output: The player's saved data claim result and session lock state.
    - Checkpoint: Use `TransferToken` and a session lock for cross-server handoff to prevent duplication; the source and target servers must not write to the same saved data at the same time.
    - Use `DataStoreService` `UpdateAsync` for atomic updates that depend on the old value; do not simulate an atomic lock with separate reads and writes.
    - The lock record should include information that distinguishes sessions and time information that can determine expiration; when releasing a lock, verify the holder again to avoid deleting a lock owned by a new session.
    - For lock concurrency semantics, retry behavior, key names, and data size limits, consult the official documentation: DataStoreService UpdateAsync and data store limits.
    - Design recovery rules for lock timeouts and unexpected server shutdowns; do not rely only on `PlayerRemoving` to release locks.

11. **Initialize target players in order**
    - Input: A player who has entered the target server and whose teleport context has passed validation.
    - Action: Assign a plot to the player first, create their character next, and then load and apply their saved data.
    - Output: The player has spawned and is ready to play.
    - Checkpoint: Follow the strict order “assign plot → create character → load saved data”; do not let the player use game features that could overwrite saved data until the data has been successfully claimed and applied.
    - Plot systems and character creation differ between games; integrate with the project's existing server-side interfaces. Do not assume Roblox provides a generic plot service.
    - If any step fails, pause player interaction, retry or exit safely according to project rules, and preserve recoverable session state.

12. **Handle a full target server**
    - Input: A party teleport request or a result indicating that the target server rejected the party.
    - Action: Add the party or members who could not enter to a server-side waiting queue, preserving their party relationship and association with the `TransferToken`.
    - Output: A clear queued status and an inspectable queue record.
    - Checkpoint: When the server is full, use “queue and fill vacancies”: once a space is available, take the next eligible group from the queue and initiate a teleport.
    - Before filling a vacancy, revalidate player online status, party members, target Place, token status, and saved data lock status.
    - If the queue is shared across servers, choose `MemoryStoreService` or a designed persistence solution; consult the official documentation for queue read and write methods, visibility timeouts, and capacity limits: MemoryStoreQueue.
    - Do not assume one failed teleport means the server is definitely full; classify failures based on the result, and record unclassifiable failures as unknown before placing them in a recoverable queue.
    - Queue cleanup should handle offline players, disbanded parties, invalid tokens, and duplicate entries to prevent the same party from being sent to fill a vacancy more than once.

13. **Define teleport failure fallback**
    - Input: A synchronous error, `TeleportInitFailed`, target server validation failure, or join initialization failure.
    - Action: Decide whether to keep the party, return to a playable state, retry via the queue, or terminate the teleport based on the failure stage.
    - Output: A status players can understand, with server-side flow status consistent with saved data lock status.
    - Checkpoint: Allow the source server to regain saved data write access only after confirming that the player is still on the source server and the target has not claimed the saved data.
    - If the target has claimed the saved data, complete the handoff or recover according to the lock rules first; the source must not continue writing at the same time.
    - Use explicit state transitions and retry limits for each attempt; if it is unclear whether a platform error is retryable, consult the official documentation: TeleportService error handling and teleport results.

14. **Record and inspect end-to-end status**
    - Input: Teleport batch, party members, target Place, and session lock changes.
    - Action: Record stage timestamps, server-side correlation IDs, failure categories, and state transitions; do not log access codes or sensitive saved data.
    - Output: A traceable teleport batch record.
    - Checkpoint: Confirm the request at the source, token at the target, saved data lock claim, and completion of join initialization.
    - Clean up completed or invalid queue and teleport records; before cleanup, confirm they will not affect an unfinished retry.

## Roblox Platform Pitfalls

- Cross-Place teleports must be initiated by the server; the client cannot decide the target Place, teammate list, or reserved server access code on behalf of the server.
- Teleporting a group of players with `TeleportAsync` requests that the party be sent as one batch; target capacity, player state, and platform failures can still prevent some or all players from completing the teleport.
- `TeleportData` is for passing limited context and should not be treated as a secure saved data channel or authorization credential. The target server must validate the token through a server-side data source.
- A teleport is not guaranteed to complete with a single API call. Both synchronous errors and `TeleportInitFailed` must be included in state management.
- Reserved server access codes are server-side information that must be protected. Consult the official documentation for teleport targets, access code reuse, and idle server lifecycle: TeleportService reserved server lifecycle.
- `DataStoreService` is suitable for persistent cross-session data; to determine whether `MemoryStoreService` is appropriate for short-term cross-server coordination, consult the official documentation based on the data's purpose and lifecycle: MemoryStoreService and DataStoreService.
- The `UpdateAsync` callback may run again in the event of a conflict. Avoid non-repeatable external side effects in the callback; consult the official documentation for callback constraints: GlobalDataStore UpdateAsync.
- A session lock must include verifiable holder information. A single Boolean value cannot identify which server owns the lock or safely handle expiration or re-entry.
- If a saved data lock timeout is too short, a server that is still running may lose ownership; if it is too long, fault recovery may be delayed. Design based on save frequency, server shutdown procedures, and recovery strategy, and validate with failure scenarios.
- Filling vacancies from a full-server queue requires explicit records of party and player status. Showing “Waiting” only on the client cannot ensure that the party is not enqueued repeatedly or taken by multiple servers at once.
- Queue order, queue retention time, storage limits, teleport player limits, and error code details depend on platform rules; when in doubt, consult the official documentation: TeleportService limits, MemoryStoreQueue limits, DataStore limits.
- Teleport capabilities and configuration may differ between Studio, test environments, and published Experiences. To validate in a published environment, consult the official documentation: TeleportService testing and publishing requirements.

## Verification Methods

1. **Send one party to the same target Place**
   - Device scenario: At least two test players form a party; use a published and fully configured Experience.
   - Steps: Initiate one party teleport from the source Place; check each player's `TransferToken` validation result and server instance identifier on the target server.
   - Pass criteria: All successfully teleported party members use the same batch context; server records can be associated with the same teleport batch; the client did not decide the target or member list.
   - Troubleshooting: Check the target `placeId`, Experience permissions, `TeleportAsync` errors, and `TeleportInitFailed` records; confirm whether capacity or player state caused partial failures.

2. **Teleport a party to a reserved server**
   - Device scenario: Two or more test players need to enter a dedicated instance.
   - Steps: The server obtains a reserved server access code for the target Place; sets the access code in the teleport options; and teleports the entire party in one call.
   - Pass criteria: Party members enter the expected reserved server; the access code is not leaked through client-readable interfaces or logs.
   - Troubleshooting: Check the `ReserveServerAsync` result, target Place configuration, teleport options, and the access code lifecycle rules in the official documentation.

3. **Teleport failure fallback**
   - Device scenario: Use a controlled invalid target configuration or create a target unavailable condition; do not use real player saved data for destructive testing.
   - Steps: Initiate a teleport, observe synchronous errors and `TeleportInitFailed`, and check the source party state, user notifications, and saved data lock.
   - Pass criteria: If players remain on the source server, they can continue playing or retry as designed; the source does not restore write access if the target has already claimed the saved data.
   - Troubleshooting: Check logs by failure stage; confirm the failure event is connected on the server, retries are protected by state, and lock release verifies the holder.

4. **Prevent duplication with cross-server data and session locks**
   - Device scenario: Two server sessions simultaneously attempt to claim the same player's saved data.
   - Steps: Attempt to claim the lock concurrently using the same player identifier; then retry with another valid or invalid `TransferToken`.
   - Pass criteria: Only one session that meets the token and lock rules receives saved data write access; the other session cannot overwrite the saved data; expired locks are handled according to the established recovery rules.
   - Troubleshooting: Check that lock updates use atomic `UpdateAsync`, that callbacks can be executed repeatedly, and that the token is associated with a server-side teleport record.

5. **Join initialization order**
   - Device scenario: Use a recognizable test plot and test saved data.
   - Steps: Teleport a player to the target server; record the order and timestamps of plot assignment, character creation, saved data claim, and saved data application.
   - Pass criteria: The order is “assign plot → create character → load saved data”; the player cannot trigger interactions that write data until the saved data has been applied successfully.
   - Troubleshooting: Check whether the initialization state machine allows parallel steps, whether interaction is paused on failure, and whether the saved data lock is still held by the correct session.

6. **Fill vacancies from a full-server queue**
   - Device scenario: Use multiple test players or controlled server capacity conditions to prevent the target from immediately accepting the entire party.
   - Steps: Initiate a teleport; confirm that the party members who could not enter are added to a server-side waiting queue; create or wait for a vacancy, then run the fill process.
   - Pass criteria: The party remains in the queue; when a vacancy becomes available, members and token are revalidated before the next group is teleported; the same party is not sent to fill a vacancy more than once.
   - Troubleshooting: Check whether queue removal and status marking are coordinated atomically, and verify offline player cleanup, duplicate entry deduplication, and target capacity checks.

7. **Repeated requests and offline members**
   - Device scenario: The party leader repeatedly initiates requests, and one party member goes offline during teleport preparation.
   - Steps: Click teleport repeatedly and take a member offline; check server-side party state, queue records, and token.
   - Pass criteria: Conflicting teleport batches are not created and executed for the same party; offline members are not treated as successfully teleported; the flow can regroup or cancel the party teleport according to project policy.
   - Troubleshooting: Check the party state lock, duplicate request deduplication, player online validation, and whether teleport state is coordinated before creating the token.

---
