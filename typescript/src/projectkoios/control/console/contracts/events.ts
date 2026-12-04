export type OpenUIStreamEvent =
  | {
      event: "ready";
      data: { model: string; provider: string };
    }
  | {
      event: "text";
      data: { delta: string };
    }
  | {
      event: "message";
      data: { text: string };
    }
  | {
      event: "settled";
      data: { aborted: boolean };
    }
  | {
      event: "error";
      data: { message: string };
    };
