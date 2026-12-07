import { type Static, Type } from "typebox";
import { WorkspaceIdentitySchema } from "./workspace.js";

export const HumanCollaboratorSchema = Type.Object({
  type: Type.Literal("human"),
  id: Type.String(),
  name: Type.String(),
  responsibility: Type.String(),
  presence: Type.Literal("not-inferred"),
});

export const PiSessionEvidenceSchema = Type.Object({
  type: Type.Literal("pi-session"),
  id: Type.String(),
  name: Type.String(),
  model: Type.String(),
  status: Type.String(),
  workspaceId: Type.String(),
  currentTask: Type.Union([Type.String(), Type.Null()]),
});

export const EvidenceAvailabilitySchema = Type.Union([
  Type.Object({ state: Type.Literal("available") }),
  Type.Object({ state: Type.Literal("unavailable"), reason: Type.String() }),
]);

export const RepositoryEvidenceSchema = Type.Object({
  branch: Type.String(),
  head: Type.String(),
  dirty: Type.Boolean(),
});

export const CollaborationSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.collaboration:2"),
  workspace: WorkspaceIdentitySchema,
  humans: Type.Array(HumanCollaboratorSchema),
  sessions: Type.Array(PiSessionEvidenceSchema),
  sessionEvidence: EvidenceAvailabilitySchema,
  repository: RepositoryEvidenceSchema,
});

export type HumanCollaborator = Static<typeof HumanCollaboratorSchema>;
export type PiSessionEvidence = Static<typeof PiSessionEvidenceSchema>;
export type EvidenceAvailability = Static<typeof EvidenceAvailabilitySchema>;
export type RepositoryEvidence = Static<typeof RepositoryEvidenceSchema>;
export type CollaborationSnapshot = Static<typeof CollaborationSnapshotSchema>;
