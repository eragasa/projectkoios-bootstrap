import { realpath, readFile, stat } from "node:fs/promises";
import path from "node:path";
import type {
  Code,
  Heading,
  Link,
  List,
  ListItem,
  Paragraph,
  Root,
  RootContent,
} from "mdast";
import { toString } from "mdast-util-to-string";
import remarkGfm from "remark-gfm";
import remarkParse from "remark-parse";
import { unified } from "unified";
import type {
  MarkdownLink,
  TaskBlock,
  TaskDocument,
  TaskProjectSnapshot,
  TaskSnapshot,
  TaskSummary,
} from "../contracts/tasks.js";

export interface TaskRepositoryConfig {
  slugPattern: string;
  maxDocumentBytes: number;
  maxSupportingDocuments: number;
}

type ParentNode = { children?: readonly unknown[] };

export class TaskRepositoryError extends Error {}

function isInside(parent: string, child: string): boolean {
  const relative = path.relative(parent, child);
  return relative === "" || (!relative.startsWith("..") && !path.isAbsolute(relative));
}

function isExternal(target: string): boolean {
  return /^[a-z][a-z0-9+.-]*:/i.test(target) || target.startsWith("//");
}

function linksIn(node: unknown): MarkdownLink[] {
  const links: MarkdownLink[] = [];
  const walk = (value: unknown): void => {
    if (!value || typeof value !== "object") return;
    const candidate = value as { type?: string; url?: string; children?: readonly unknown[] };
    if (candidate.type === "link" && typeof candidate.url === "string") {
      links.push({ label: toString(value as Link), target: candidate.url });
    }
    for (const child of candidate.children ?? []) walk(child);
  };
  walk(node);
  return links;
}

function listItems(node: List): TaskBlock {
  return {
    type: "list",
    ordered: node.ordered === true,
    items: node.children.map((item: ListItem) => ({
      text: toString(item).trim(),
      checked: typeof item.checked === "boolean" ? item.checked : null,
      links: linksIn(item),
    })),
  };
}

function blockFrom(node: RootContent): TaskBlock | undefined {
  if (node.type === "heading") {
    const heading = node as Heading;
    return { type: "heading", depth: heading.depth, text: toString(heading).trim() };
  }
  if (node.type === "paragraph") {
    const paragraph = node as Paragraph;
    return {
      type: "paragraph",
      text: toString(paragraph).trim(),
      links: linksIn(paragraph),
    };
  }
  if (node.type === "list") return listItems(node as List);
  if (node.type === "code") {
    const code = node as Code;
    return { type: "code", language: code.lang ?? null, value: code.value };
  }
  if (node.type === "blockquote") {
    return {
      type: "paragraph",
      text: toString(node).trim(),
      links: linksIn(node),
    };
  }
  return undefined;
}

function parseMarkdown(sourcePath: string, markdown: string): { root: Root; document: TaskDocument } {
  const root = unified().use(remarkParse).use(remarkGfm).parse(markdown) as Root;
  const titleNode = root.children.find(
    (node): node is Heading => node.type === "heading" && node.depth === 1,
  );
  const blocks = root.children
    .map(blockFrom)
    .filter((block): block is TaskBlock => block !== undefined);
  return {
    root,
    document: {
      sourcePath,
      title: titleNode ? toString(titleNode).trim() : path.basename(sourcePath),
      blocks,
    },
  };
}

function localTarget(target: string): string | undefined {
  if (isExternal(target) || target.startsWith("#") || target.startsWith("/")) return undefined;
  const withoutFragment = target.split("#", 1)[0]?.split("?", 1)[0] ?? "";
  if (!withoutFragment) return undefined;
  try {
    return decodeURIComponent(withoutFragment);
  } catch {
    return undefined;
  }
}

function taskSummaries(root: Root, slugPattern: RegExp): TaskSummary[] {
  const summaries: TaskSummary[] = [];
  let group = "Tasks";
  for (const node of root.children) {
    if (node.type === "heading") {
      group = toString(node).trim();
      continue;
    }
    if (node.type !== "list") continue;
    for (const item of node.children) {
      const link = linksIn(item)[0];
      if (!link) continue;
      const target = localTarget(link.target);
      if (!target) continue;
      const normalized = path.posix.normalize(target.replaceAll("\\", "/"));
      const slug = normalized.split("/")[0] ?? "";
      if (!slugPattern.test(slug) || normalized.startsWith("..")) continue;
      summaries.push({
        slug,
        title: link.label,
        checked: typeof item.checked === "boolean" ? item.checked : null,
        group,
        sourcePath: `docs/tasks/${slug}/index.md`,
      });
    }
  }
  return summaries;
}

function allLinks(node: ParentNode): MarkdownLink[] {
  return linksIn(node);
}

export class TaskRepository {
  private readonly repositoryRoot: string;
  private readonly tasksRoot: string;
  private readonly slugPattern: RegExp;

  public constructor(
    repositoryRoot: string,
    private readonly config: TaskRepositoryConfig,
  ) {
    this.repositoryRoot = path.resolve(repositoryRoot);
    this.tasksRoot = path.join(this.repositoryRoot, "docs", "tasks");
    this.slugPattern = new RegExp(config.slugPattern);
  }

  public async loadProject(): Promise<TaskProjectSnapshot> {
    const tasksRoot = await this.canonicalTasksRoot();
    const { root, document } = await this.readDocument(
      path.join(tasksRoot, "index.md"),
      tasksRoot,
    );
    return {
      schema: "projectkoios.control.task-project:1",
      document,
      tasks: taskSummaries(root, this.slugPattern),
    };
  }

  public async loadTask(slug: string): Promise<TaskSnapshot> {
    if (!this.slugPattern.test(slug)) throw new TaskRepositoryError("invalid task slug");
    const tasksRoot = await this.canonicalTasksRoot();
    const taskDirectory = await realpath(path.join(tasksRoot, slug)).catch(() => {
      throw new TaskRepositoryError("task does not exist");
    });
    if (!isInside(tasksRoot, taskDirectory)) {
      throw new TaskRepositoryError("task directory escapes docs/tasks");
    }
    const indexPath = path.join(taskDirectory, "index.md");
    const { root, document } = await this.readDocument(indexPath, taskDirectory);
    const supportingDocuments: TaskDocument[] = [];
    const seen = new Set<string>([await realpath(indexPath)]);
    for (const link of allLinks(root)) {
      const target = localTarget(link.target);
      if (!target) continue;
      let candidate = path.resolve(path.dirname(indexPath), target);
      if (!isInside(taskDirectory, candidate)) continue;
      const candidateStats = await stat(candidate).catch(() => undefined);
      if (candidateStats?.isDirectory()) candidate = path.join(candidate, "index.md");
      if (path.extname(candidate) !== ".md") {
        throw new TaskRepositoryError("unsupported supporting document type");
      }
      const canonical = await realpath(candidate).catch(() => {
        throw new TaskRepositoryError("supporting document does not exist");
      });
      if (seen.has(canonical)) continue;
      if (!isInside(taskDirectory, canonical)) {
        throw new TaskRepositoryError("supporting document escapes task directory");
      }
      if (supportingDocuments.length >= this.config.maxSupportingDocuments) {
        throw new TaskRepositoryError("task has too many supporting documents");
      }
      seen.add(canonical);
      supportingDocuments.push((await this.readDocument(canonical, taskDirectory)).document);
    }
    return {
      schema: "projectkoios.control.task:1",
      slug,
      document,
      supportingDocuments,
    };
  }

  private async canonicalTasksRoot(): Promise<string> {
    const repositoryRoot = await realpath(this.repositoryRoot);
    const tasksRoot = await realpath(this.tasksRoot).catch(() => {
      throw new TaskRepositoryError("docs/tasks does not exist");
    });
    if (!isInside(repositoryRoot, tasksRoot)) {
      throw new TaskRepositoryError("docs/tasks escapes repository root");
    }
    return tasksRoot;
  }

  private async readDocument(
    requestedPath: string,
    boundary: string,
  ): Promise<{ root: Root; document: TaskDocument }> {
    const canonicalBoundary = await realpath(boundary);
    const canonical = await realpath(requestedPath).catch(() => {
      throw new TaskRepositoryError("task document does not exist");
    });
    if (!isInside(canonicalBoundary, canonical)) {
      throw new TaskRepositoryError("task document escapes its boundary");
    }
    const metadata = await stat(canonical);
    if (!metadata.isFile()) throw new TaskRepositoryError("task document is not a file");
    if (metadata.size > this.config.maxDocumentBytes) {
      throw new TaskRepositoryError("task document exceeds byte limit");
    }
    const markdown = await readFile(canonical, "utf8");
    const relative = path.relative(this.repositoryRoot, canonical).split(path.sep).join("/");
    return parseMarkdown(relative, markdown);
  }
}
