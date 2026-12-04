import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const fixturePath = new URL(
  "../../python/tests/fixtures/pi_intercom/remote_session_response_public_observations.json",
  import.meta.url,
);
const fixture = JSON.parse(await readFile(fixturePath, "utf8"));
const observations = fixture.observations;

test("fixture records the reviewed Pi and pi-intercom baselines", () => {
  assert.equal(fixture.schemaVersion, 1);
  assert.deepEqual(fixture.sourceVersions, {
    piCodingAgent: "1.8.0",
    piIntercom: "0.19.0",
  });
});

test("public tool lifecycle classifies an ask but does not expose its message ID at creation", () => {
  const start = observations.askToolExecutionStart;

  assert.equal(start.toolName, "intercom");
  assert.equal(start.input.action, "ask");
  assert.equal(start.input.messageId, undefined);
  assert.equal(start.messageId, undefined);
});

test("the durable sent entry exposes an ask ID without its operation or tool-call identity", () => {
  const entry = observations.askSentEntryWhileWaiting;

  assert.equal(entry.customType, "intercom_sent");
  assert.equal(entry.data.messageId, "ask-message-1");
  assert.equal(entry.data.action, undefined);
  assert.equal(entry.data.expectsReply, undefined);
  assert.equal(entry.data.toolCallId, undefined);
});

test("a successful blocking ask omits the outbound and matching reply IDs from its public result records", () => {
  const result = observations.askSuccessfulToolResult;
  const received = observations.askReceivedEntry;

  assert.equal(result.input.action, "ask");
  assert.equal(result.details.messageId, undefined);
  assert.equal(result.details.replyMessageId, undefined);
  assert.equal(received.data.messageId, "reply-message-1");
  assert.equal(received.data.message.replyTo, undefined);
  assert.equal(received.data.replyTo, undefined);
});

test("an ordinary send exposes transport delivery but transport delivery is not a response", () => {
  const result = observations.sendToolResult;

  assert.equal(result.input.action, "send");
  assert.equal(result.input.noWake, true);
  assert.equal(result.details.messageId, "send-message-1");
  assert.equal(result.details.delivery, "socket_delivered");
  assert.equal(result.details.replyMessageId, undefined);
  assert.equal(result.details.responseReceived, undefined);
});

test("injected explicit and late replies retain their exact original message relationships", () => {
  const explicit = observations.explicitReplyCustomMessage.details.message;
  const late = observations.lateReplyCustomMessage.details.message;

  assert.equal(explicit.replyTo, "send-message-2");
  assert.equal(late.lateReplyTo, "ask-message-2");
});

test("cancel confirms only that the cancellation request was delivered", () => {
  const result = observations.cancelToolResult;

  assert.equal(result.input.action, "cancel");
  assert.equal(result.details.messageId, "ask-message-3");
  assert.equal(result.details.delivered, true);
  assert.equal(result.details.status, undefined);
  assert.equal(result.details.cancelled, undefined);
  assert.equal(result.details.cancellationRequested, undefined);
});

test("a successful superseding send exposes the authored replacement edge", () => {
  const result = observations.supersedingSendToolResult;

  assert.equal(result.input.supersedes, "ask-message-4");
  assert.equal(result.details.messageId, "replacement-message-1");
  assert.equal(result.details.delivered, true);
});

test("the public pi-intercom event bus has no receipt, reply, or control lifecycle event", () => {
  assert.ok(fixture.publicEventNames.includes("intercom:outbox-result"));
  assert.ok(!fixture.publicEventNames.includes("intercom:message-receipt"));
  assert.ok(!fixture.publicEventNames.includes("intercom:message-control"));
  assert.ok(!fixture.publicEventNames.includes("intercom:reply-received"));

  const outbox = observations.extensionOutboxResult.payload;
  assert.equal(outbox.status, "sent");
  assert.equal(outbox.messageId, "extension-request-1");
  assert.equal(outbox.delivery, undefined);
  assert.equal(outbox.replyTo, undefined);
  assert.equal(outbox.receipt, undefined);
});
