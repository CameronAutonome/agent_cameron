# Identity Aggregator Tool

## Purpose
Provides a consolidated view of all agent identities and protocols within the `agents/` directory. This reduces the need for multiple manual file searches and reads when auditing agent behaviors or identities.

## Usage
Run the PowerShell script from the project root:
`.\tools\identity_aggregator.ps1`

## Logic
- Scans `agents/` recursively.
- Matches files: `identity.md`, `protocol.md`, and `*_identity.md`.
- Outputs formatted content of all matching files.

## Impact
Reduces the time to get a full "agent landscape" view from several minutes of exploration to a few seconds of execution.
