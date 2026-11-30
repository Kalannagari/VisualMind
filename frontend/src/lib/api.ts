export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.method && options.method !== "GET")
    headers.set("X-VisualMind-Request", "1");
  if (options.body && !(options.body instanceof FormData))
    headers.set("Content-Type", "application/json");
  const response = await fetch("/api/v1" + path, {
    ...options,
    headers,
    cache: "no-store",
    credentials: "same-origin",
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new ApiError(
      response.status,
      typeof data.detail === "string"
        ? data.detail
        : "The request could not be completed.",
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
export type Brief = {
  id: string;
  title: string;
  level: string;
  status: "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";
  stage: string;
  created_at: string;
};
export type Chapter = {
  id: string;
  title: string;
  sequence: number;
  concepts: string[];
  steps: string[];
  example: string;
  takeaway: string;
  scenes: { id: string; title: string; explanation: string }[];
};
export type Lesson = Brief & {
  chapters: Chapter[];
  overview?: string;
  objectives?: string[];
  takeaways?: string[];
};
