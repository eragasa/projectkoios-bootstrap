import { type Static, Type } from "typebox";

export const WORKSPACE_ID_PATTERN = "^ws_[0-9a-f]{32}$";
export const WORKSPACE_PUBLIC_SCHEMA = "projectkoios.control.workspace:1";

export const WorkspaceIdentitySchema = Type.Object({
  schema: Type.Literal(WORKSPACE_PUBLIC_SCHEMA),
  id: Type.String({ pattern: WORKSPACE_ID_PATTERN }),
  label: Type.String({ minLength: 1, maxLength: 128 }),
});

export type WorkspaceIdentity = Static<typeof WorkspaceIdentitySchema>;
