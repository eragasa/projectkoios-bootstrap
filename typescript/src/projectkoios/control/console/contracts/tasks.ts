import { type Static, Type } from "typebox";

export const MarkdownLinkSchema = Type.Object({
  label: Type.String(),
  target: Type.String(),
});

export const HeadingBlockSchema = Type.Object({
  type: Type.Literal("heading"),
  depth: Type.Integer({ minimum: 1, maximum: 6 }),
  text: Type.String(),
});

export const ParagraphBlockSchema = Type.Object({
  type: Type.Literal("paragraph"),
  text: Type.String(),
  links: Type.Array(MarkdownLinkSchema),
});

export const ListItemSchema = Type.Object({
  text: Type.String(),
  checked: Type.Union([Type.Boolean(), Type.Null()]),
  links: Type.Array(MarkdownLinkSchema),
});

export const ListBlockSchema = Type.Object({
  type: Type.Literal("list"),
  ordered: Type.Boolean(),
  items: Type.Array(ListItemSchema),
});

export const CodeBlockSchema = Type.Object({
  type: Type.Literal("code"),
  language: Type.Union([Type.String(), Type.Null()]),
  value: Type.String(),
});

export const TaskBlockSchema = Type.Union([
  HeadingBlockSchema,
  ParagraphBlockSchema,
  ListBlockSchema,
  CodeBlockSchema,
]);

export const TaskSummarySchema = Type.Object({
  slug: Type.String(),
  title: Type.String(),
  checked: Type.Union([Type.Boolean(), Type.Null()]),
  group: Type.String(),
  sourcePath: Type.String(),
});

export const TaskDocumentSchema = Type.Object({
  sourcePath: Type.String(),
  title: Type.String(),
  blocks: Type.Array(TaskBlockSchema),
});

export const TaskProjectSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task-project:1"),
  document: TaskDocumentSchema,
  tasks: Type.Array(TaskSummarySchema),
});

export const TaskSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task:1"),
  slug: Type.String(),
  document: TaskDocumentSchema,
  supportingDocuments: Type.Array(TaskDocumentSchema),
});

export type MarkdownLink = Static<typeof MarkdownLinkSchema>;
export type TaskBlock = Static<typeof TaskBlockSchema>;
export type TaskSummary = Static<typeof TaskSummarySchema>;
export type TaskDocument = Static<typeof TaskDocumentSchema>;
export type TaskProjectSnapshot = Static<typeof TaskProjectSnapshotSchema>;
export type TaskSnapshot = Static<typeof TaskSnapshotSchema>;
