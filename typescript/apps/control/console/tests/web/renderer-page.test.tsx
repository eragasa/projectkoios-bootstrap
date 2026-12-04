/** @vitest-environment jsdom */

import React from "react";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { RendererPage } from "../../src/web/RendererPage.js";

afterEach(cleanup);

describe("RendererPage", () => {
  it("reports malformed OpenUI without executing arbitrary content", async () => {
    render(<RendererPage />);
    window.dispatchEvent(
      new MessageEvent("message", {
        source: window,
        data: {
          type: "render",
          response: "root = UnknownComponent(\"<script>bad()</script>\")",
          streaming: false,
        },
      }),
    );

    await waitFor(() => {
      expect(
        screen.getByText("The generated response was not valid for the read-only UI library."),
      ).toBeTruthy();
    });
    expect(document.querySelector("script")).toBeNull();
  });
});
