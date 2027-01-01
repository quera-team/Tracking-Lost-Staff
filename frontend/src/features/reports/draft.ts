import type { Submission, Trip } from "../../services/contracts.ts";

export type Draft = {
  trip?: Trip;
  category_id: string;
  title: string;
  description: string;
};

export const emptyDraft: Draft = { category_id: "", title: "", description: "" };

export function validate(draft: Draft) {
  return {
    category_id: draft.category_id ? "" : "دسته وسیله را انتخاب کنید.",
    title: draft.title.trim() ? "" : "عنوان گزارش را بنویسید.",
    description: draft.description.trim() ? "" : "توضیحات را بنویسید.",
  };
}

// TODO(#33): confirm that the description supplies the initial message.
export function prepare(draft: Draft): Submission {
  const description = draft.description.trim();
  return {
    key: crypto.randomUUID(),
    body: {
      ...(draft.trip && { trip_id: draft.trip.id }),
      category_id: draft.category_id,
      title: draft.title.trim(),
      description,
      initial_message: { client_message_id: crypto.randomUUID(), body: description },
    },
  };
}
