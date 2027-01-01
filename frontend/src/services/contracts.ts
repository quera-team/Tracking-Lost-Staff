// Projections used by the UI. TODO(D-022): align with the approved API vocabulary.
export type User = {
  id: string;
  email: string;
  display_name: string;
  role: "PASSENGER" | "SUPPORT_AGENT";
  is_active: boolean;
};

export type Trip = { id: string; route: string; started_at: string };
export type Category = { id: string; title: string };
export const statuses = ["AI_ACTIVE", "WAITING_FOR_AGENT", "IN_PROGRESS", "CLOSED"] as const;
export const priorities = ["NORMAL", "HIGH", "URGENT"] as const;
export type Status = (typeof statuses)[number];
export type Report = {
  id: string;
  case_number: string;
  title: string;
  status: Status;
  priority: (typeof priorities)[number];
  item: { category_id: string; category: string };
  created_at: string;
  version: number;
};

export type Submission = {
  key: string;
  body: {
    trip_id?: string;
    title: string;
    category_id: string;
    description: string;
    initial_message: { client_message_id: string; body: string };
  };
};

export type Credentials = { email: string; password: string };
export type Page<T = Report> = { items: T[]; next_cursor?: string | null };

export interface Service {
  tripRequired?: boolean;
  descriptionLimit?: number;
  register(input: Credentials & { display_name: string }): Promise<void>;
  login(input: Credentials): Promise<User>;
  logout(): void;
  trips(): Promise<Trip[]>;
  categories(): Promise<Category[]>;
  list(cursor?: string): Promise<Page>;
  supportList(cursor?: string): Promise<Page>;
  submit(input: Submission): Promise<Report>;
}

type Code =
  | "INVALID_LOGIN"
  | "REGISTRATION"
  | "EXPIRED"
  | "STALE"
  | "DENIED"
  | "NOT_FOUND"
  | "VALIDATION"
  | "CONFLICT"
  | "LIMITED"
  | "UNCONFIRMED"
  | "UNAVAILABLE";

export class ServiceError extends Error {
  readonly code: Code;
  readonly requestId?: string;
  constructor(code: Code, requestId?: string) {
    super(code);
    this.code = code;
    this.requestId = requestId;
  }
}

export function errorCode(error: unknown): Code {
  return error instanceof ServiceError ? error.code : "UNAVAILABLE";
}
