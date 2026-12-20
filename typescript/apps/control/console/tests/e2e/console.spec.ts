import { readFileSync } from "node:fs";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";

function captureBrowserFailures(page: Page): {
  consoleErrors: string[];
  pageErrors: string[];
  serverErrors: string[];
} {
  const failures = {
    consoleErrors: [] as string[],
    pageErrors: [] as string[],
    serverErrors: [] as string[],
  };
  page.on("console", message => {
    if (message.type() === "error") failures.consoleErrors.push(message.text());
  });
  page.on("pageerror", error => failures.pageErrors.push(error.message));
  page.on("response", response => {
    if (response.status() >= 500) {
      failures.serverErrors.push(`${response.status()} ${response.url()}`);
    }
  });
  return failures;
}

test("renders and navigates every deterministic console view", async ({ page }) => {
  const failures = captureBrowserFailures(page);
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Coordination at a glance" })).toBeVisible();
  await expect(page.getByText("Error: Internal Server Error")).toHaveCount(0);
  await expect(page.getByText("Configured task documents")).toBeVisible();

  const navigation = page.getByRole("navigation", { name: "Console views" });
  const views = [
    "All tasks",
    "Dependencies",
    "Collaborators",
    "Active work",
    "Reviews & handoffs",
    "Coordination risks",
    "Pi session",
    "Overview",
  ];
  for (const view of views) {
    await navigation.getByRole("button", { name: view }).click();
    await expect(
      page.getByRole("heading", {
        name: view === "Overview" ? "Coordination at a glance" : view,
        exact: true,
      }),
    ).toBeVisible();
  }

  await navigation.getByRole("button", { name: "Dependencies" }).click();
  await expect(page.locator(".react-flow__node").first()).toBeVisible();

  await navigation.getByRole("button", { name: "Reviews & handoffs" }).click();
  await expect(page.getByText(/does not assert owners, reviewers, handoffs/)).toBeVisible();

  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});

test("filters tasks and renders the controlled adaptive preview", async ({ context, page }) => {
  const failures = captureBrowserFailures(page);
  await page.goto("/");
  await page.getByRole("button", { name: "All tasks" }).click();

  await expect(page.getByText("Dependency layers, not dates or durations")).toBeVisible();
  const roadmap = page.getByRole("img", {
    name: /Deliver the Python-first Pi agent and task-management console MVP dependency roadmap/,
  });
  await expect(roadmap).toBeVisible();
  expect(await roadmap.locator("path[data-prerequisite][data-dependent]").count())
    .toBeGreaterThan(0);
  const consoleTree = page.getByRole("tree", {
    name: /Deliver the Python-first Pi agent and task-management console MVP task hierarchy/,
  });
  await consoleTree.getByRole("button", {
    name: "Validate the Python-first agent-console MVP validate-python-first-console",
    exact: true,
  }).click();
  expect(await roadmap.locator(".dependency-roadmap-edge.selected").count())
    .toBeGreaterThan(0);
  const validateMarker = roadmap.locator(
    'circle[data-task-id$="#validate-python-first-console"]',
  );
  const inspectorPanel = page.getByRole("complementary", { name: "Task details" });
  await inspectorPanel.getByRole("button", { name: "Close task details" }).click();
  await expect.poll(async () => {
    const markerBounds = await validateMarker.boundingBox();
    const roadmapBounds = await roadmap.locator("..").boundingBox();
    if (!markerBounds || !roadmapBounds) return Number.POSITIVE_INFINITY;
    return Math.abs(
      markerBounds.x + markerBounds.width / 2
      - (roadmapBounds.x + roadmapBounds.width / 2),
    );
  }).toBeLessThanOrEqual(2);

  const toolMarker = roadmap.locator(
    'circle[data-task-id$="#enable-python-repository-tools"]',
  );
  await toolMarker.click();
  const toolHeading = inspectorPanel.getByRole("heading", {
    name: "Enable bounded Python repository tools for the agent",
  });
  await expect(toolHeading).toBeVisible();
  await inspectorPanel.getByRole("button", { name: "Close task details" }).click();
  await toolMarker.focus();
  await page.keyboard.press("Enter");
  await expect(toolHeading).toBeVisible();
  await inspectorPanel.getByRole("button", { name: "Close task details" }).click();

  const rootToggle = consoleTree.getByRole("button", {
    name: "Collapse children of Deliver the Python-first Pi agent and task-management console MVP",
  });
  const childTask = consoleTree.getByRole("button", {
    name: "Establish the Python repository-workspace context establish-repository-workspace-context",
    exact: true,
  });
  await expect(childTask).toBeVisible();
  await rootToggle.click();
  await expect(childTask).toBeHidden();
  await consoleTree.getByRole("button", {
    name: "Expand children of Deliver the Python-first Pi agent and task-management console MVP",
  }).click();
  await expect(childTask).toBeVisible();

  const filter = page.getByLabel("Filter tasks");
  await filter.fill("task-context");
  const taskNode = page.getByRole("treeitem").filter({
    hasText: "establish-task-context-bridge",
  }).first();
  await expect(taskNode).toBeVisible();
  await taskNode.getByRole("button", {
    name: "Establish the full-duplex task-context bridge establish-task-context-bridge",
    exact: true,
  }).click();
  const inspector = page.getByRole("complementary", { name: "Task details" });
  await expect(inspector.getByRole("heading", {
    name: "Establish the full-duplex task-context bridge",
  })).toBeVisible();
  await expect(inspector.getByRole("heading", { name: "Objective" })).toBeVisible();
  const acceptance = inspector.locator('details[aria-label="Acceptance"]');
  await expect(acceptance).not.toHaveAttribute("open", "");
  await acceptance.locator("summary").click();
  await expect(acceptance).toHaveAttribute("open", "");

  const previewPromise = context.waitForEvent("page");
  await page.getByRole("link", { name: "Open adaptive preview" }).click();
  const preview = await previewPromise;
  const previewFailures = captureBrowserFailures(preview);
  await preview.waitForLoadState("domcontentloaded");
  await expect(preview.getByRole("button", { name: "Generate preview" })).toBeEnabled();
  await preview.getByRole("button", { name: "Generate preview" }).click();
  await expect(preview.getByText("Generation complete")).toBeVisible();
  const previewFrame = preview.locator('iframe[title="Generated OpenUI preview"]');
  await expect(previewFrame).toHaveAttribute("sandbox", "allow-scripts");
  await expect(
    preview.frameLocator('iframe[title="Generated OpenUI preview"]').getByText("Browser audit"),
  ).toBeVisible();

  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
  expect(previewFailures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});

test("exercises the browser Pi session without a provider call", async ({ page }) => {
  const failures = captureBrowserFailures(page);
  await page.goto("/");
  const navigation = page.getByRole("navigation", { name: "Console views" });
  await navigation.getByRole("button", { name: "Pi session" }).click();

  await expect(page.getByText("No browser session selected")).toBeVisible();
  const persistedSession = page.getByRole("button", { name: /Persisted E2E session/ });
  await persistedSession.click();
  await expect(persistedSession).toBeDisabled();

  await page.getByRole("button", { name: "New session" }).click();
  await expect(page.getByRole("heading", { name: "E2E browser session" })).toBeVisible();

  await page.getByPlaceholder("Prompt the active Pi session").fill("Run the browser audit");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(page.getByText("Session settled")).toBeVisible();
  await expect(
    page.getByText("Browser audit response.", { exact: false }).last(),
  ).toBeVisible();

  await page.getByRole("button", { name: "Render contained OpenUI" }).click();
  await expect(page.locator('iframe[title="Assistant-produced OpenUI"]'))
    .toHaveAttribute("sandbox", "allow-scripts");
  await expect(
    page.frameLocator('iframe[title="Assistant-produced OpenUI"]').getByText("Browser audit"),
  ).toBeVisible();

  await page.reload();
  await page.getByRole("navigation", { name: "Console views" })
    .getByRole("button", { name: "Pi session" }).click();
  await expect(
    page.getByText("Browser audit response.", { exact: false }).last(),
  ).toBeVisible();

  await page.getByPlaceholder("Prompt the active Pi session").fill("Wait for abort");
  await page.getByRole("button", { name: "Send" }).click();
  const abort = page.getByRole("button", { name: "Abort" });
  await expect(abort).toBeEnabled();
  await abort.click();
  await expect(page.getByText("Session aborted")).toBeVisible();
  await expect(abort).toBeDisabled();

  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});

test("collapses the desktop navigation and task-details panes", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await page.getByRole("button", { name: "All tasks" }).click();

  const navigation = page.locator(".console-nav");
  const workspace = page.locator(".task-tree-panel");
  const initialNavigationBounds = await navigation.boundingBox();
  const initialWorkspaceBounds = await workspace.boundingBox();
  expect(initialNavigationBounds).not.toBeNull();
  expect(initialWorkspaceBounds).not.toBeNull();

  await page.getByRole("button", { name: "Collapse navigation" }).click();
  await expect(page.getByRole("button", { name: "Expand navigation" })).toBeVisible();
  await expect.poll(async () => (await navigation.boundingBox())?.width ?? Number.POSITIVE_INFINITY)
    .toBeLessThan(100);

  const inspector = page.getByRole("complementary", { name: "Task details" });
  await inspector.getByRole("button", { name: "Close task details" }).click();
  await expect(inspector).toBeHidden();
  await expect(page.getByRole("button", { name: "Task details" })).toBeVisible();
  await expect.poll(async () => (await workspace.boundingBox())?.width ?? 0)
    .toBeGreaterThan(initialWorkspaceBounds!.width);

  await page.getByRole("button", { name: "Task details" }).click();
  await expect(inspector).toBeVisible();
  await page.getByRole("button", { name: "Expand navigation" }).click();
  await expect.poll(async () => (await navigation.boundingBox())?.width ?? 0)
    .toBeGreaterThan(200);
});

test("keeps the narrow layout bounded and keyboard reachable", async ({ page }) => {
  const failures = captureBrowserFailures(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Coordination at a glance" })).toBeVisible();

  const layoutEvidence = await page.evaluate(() => ({
    horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
    overflowingElements: [document.body, ...document.body.querySelectorAll("*")].flatMap(element => {
      const style = window.getComputedStyle(element);
      const overflow = element.scrollWidth - element.clientWidth;
      if (overflow <= 1 || ["auto", "hidden", "scroll"].includes(style.overflowX)) {
        return [];
      }
      return [{
        tag: element.tagName,
        className: element.getAttribute("class") ?? "",
        text: (element.textContent ?? "").trim().slice(0, 80),
        clientWidth: element.clientWidth,
        scrollWidth: element.scrollWidth,
      }];
    }),
  }));
  expect(layoutEvidence.horizontalOverflow, JSON.stringify(layoutEvidence)).toBeLessThanOrEqual(1);
  expect(layoutEvidence.overflowingElements).toEqual([]);

  await page.keyboard.press("Tab");
  const focusedTag = await page.evaluate(() => document.activeElement?.tagName ?? "");
  expect(["A", "BUTTON", "INPUT", "TEXTAREA"]).toContain(focusedTag);

  const unnamedButtons = await page.locator("button").evaluateAll(buttons =>
    buttons.filter(button => (button.textContent ?? "").trim() === "" && !button.getAttribute("aria-label"))
      .length,
  );
  expect(unnamedButtons).toBe(0);
  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});

test("keeps task details reachable at constrained desktop widths", async ({ page }) => {
  const failures = captureBrowserFailures(page);
  await page.setViewportSize({ width: 1100, height: 800 });
  await page.goto("/");

  const inspector = page.getByRole("complementary", { name: "Task details" });
  await expect(inspector).toBeHidden();
  await expect(page.getByRole("button", { name: "Task details" })).toBeVisible();

  await page.getByRole("button", { name: "All tasks" }).click();
  await page.getByLabel("Filter tasks").fill("task-context");
  await page.getByRole("treeitem").filter({
    hasText: "establish-task-context-bridge",
  }).first().getByRole("button", {
    name: "Establish the full-duplex task-context bridge establish-task-context-bridge",
    exact: true,
  }).click();

  await expect(inspector).toBeVisible();
  await expect(inspector.getByRole("heading", {
    name: "Establish the full-duplex task-context bridge",
  })).toBeVisible();
  await expect.poll(async () => {
    const bounds = await inspector.boundingBox();
    return bounds ? Math.ceil(bounds.x + bounds.width) : Number.POSITIVE_INFINITY;
  }).toBeLessThanOrEqual(1100);
  const bounds = await inspector.boundingBox();
  expect(bounds).not.toBeNull();
  expect(bounds!.x).toBeGreaterThanOrEqual(0);

  await inspector.getByRole("button", { name: "Close task details" }).click();
  await expect(inspector).toBeHidden();
  await page.getByRole("button", { name: "Task details" }).click();
  await expect(inspector).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(inspector).toBeHidden();

  const horizontalOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth - window.innerWidth,
  );
  expect(horizontalOverflow).toBeLessThanOrEqual(1);
  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});

test("serves bounded APIs and rejects cross-origin mutation", async ({ request }) => {
  const project = await request.get("/api/project");
  expect(project.ok()).toBe(true);
  expect((await project.json()).schema).toBe("projectkoios.control.task-project:2");

  const collaboration = await request.get("/api/collaboration");
  expect(collaboration.ok()).toBe(true);
  const collaborationBody = await collaboration.json() as {
    schema: string;
    workspace: { id: string; label: string };
  };
  expect(collaborationBody.schema).toBe("projectkoios.control.collaboration:2");
  expect(collaborationBody.workspace).toEqual({
    schema: "projectkoios.control.workspace:1",
    id: "ws_10db79a1fac9422da4c192e5d87954a5",
    label: "Project Koios Bootstrap",
  });
  expect(JSON.stringify(collaborationBody)).not.toContain(
    path.resolve(process.cwd(), ".."),
  );

  const edit = await request.get(
    "/api/task/edit?task=projectkoios.tasks.pi-agent-console-mvp%23move-task-management-to-python",
  );
  expect(edit.ok()).toBe(true);
  const editBody = await edit.json() as {
    schema: string;
    taskId: string;
    sourceDigest: string;
    task: Record<string, unknown>;
  };
  expect(editBody.schema).toBe("projectkoios.control.task-edit:1");
  expect(editBody.sourceDigest).toMatch(/^[0-9a-f]{64}$/u);
  expect(JSON.stringify(editBody)).not.toContain(path.resolve(process.cwd(), ".."));
  const sourcePath = path.resolve(
    process.cwd(),
    "..",
    "specs/json/tasks/pi-agent-console-mvp.json",
  );
  const sourceBefore = readFileSync(sourcePath, "utf8");
  const updatedTitle = `${String(editBody.task.title)} (browser audit)`;
  const changed = await request.post("/api/task/edit", {
    data: {
      taskId: editBody.taskId,
      sourceDigest: editBody.sourceDigest,
      task: { ...editBody.task, title: updatedTitle },
    },
  });
  expect(changed.ok()).toBe(true);
  const changedBody = await changed.json() as {
    schema: string;
    changed: boolean;
    git: {
      paths: string[];
      status: Array<{ path: string }>;
      diff: string;
      diffTruncated: boolean;
    };
  };
  expect(changedBody.schema).toBe("projectkoios.control.task-edit-result:1");
  expect(changedBody.changed).toBe(true);
  expect(changedBody.git.paths).toEqual([
    "specs/json/tasks/pi-agent-console-mvp.json",
    "docs/tasks/pi-agent-console-mvp.md",
  ]);
  expect(changedBody.git.status.map(entry => entry.path).sort()).toEqual([
    "docs/tasks/pi-agent-console-mvp.md",
    "specs/json/tasks/pi-agent-console-mvp.json",
  ]);
  expect(changedBody.git.diff).toContain(updatedTitle);
  expect(changedBody.git.diffTruncated).toBe(false);
  expect(readFileSync(sourcePath, "utf8")).toBe(sourceBefore);

  const stale = await request.post("/api/task/edit", {
    data: {
      taskId: editBody.taskId,
      sourceDigest: editBody.sourceDigest,
      task: editBody.task,
    },
  });
  expect(stale.status()).toBe(409);

  const session = await request.get("/api/pi/session");
  expect(session.ok()).toBe(true);
  expect((await session.json()).schema).toBe("projectkoios.control.pi-browser-session:1");

  const rejected = await request.post("/api/pi/session", {
    headers: { Origin: "https://example.invalid" },
    data: { action: "create" },
  });
  expect(rejected.status()).toBe(403);
});

test("applies a deterministic repository edit only inside the disposable fixture", async ({ page }) => {
  const failures = captureBrowserFailures(page);
  const sourceReadme = path.resolve(process.cwd(), "..", "README.md");
  const sourceBefore = readFileSync(sourceReadme, "utf8");

  await page.goto("/");
  await page.getByRole("navigation", { name: "Console views" })
    .getByRole("button", { name: "Pi session" }).click();
  await page.getByRole("button", { name: "New session" }).click();
  await page.getByPlaceholder("Prompt the active Pi session")
    .fill("Run repository mutation audit");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText("Session settled")).toBeVisible();
  await expect(page.getByText("Repository mutation audit passed.", { exact: false }))
    .toBeVisible();
  await expect(page.getByText("Git status contains README.md.", { exact: false }))
    .toBeVisible();
  await expect(page.getByText("Hostile path rejected.", { exact: false }))
    .toBeVisible();
  expect(readFileSync(sourceReadme, "utf8")).toBe(sourceBefore);
  expect(failures).toEqual({ consoleErrors: [], pageErrors: [], serverErrors: [] });
});
