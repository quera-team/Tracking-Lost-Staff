import type { Category, Report, Trip, User } from "../src/services/contracts.ts";

export const passenger: User = {
  id: crypto.randomUUID(),
  email: "sara@example.com",
  display_name: "سارا امینی",
  role: "PASSENGER",
  is_active: true,
};
export const operator: User = {
  id: crypto.randomUUID(),
  email: "operator@example.com",
  display_name: "کارشناس پشتیبانی",
  role: "SUPPORT_AGENT",
  is_active: true,
};

// TODO(#33): replace the local trip summary and category list with agreed DTOs.
export const categories: Category[] = [
  "کیف",
  "لوازم الکترونیکی",
  "کلید",
  "عینک",
  "مدارک و کارت",
  "ساعت",
].map((title) => ({ id: crypto.randomUUID(), title }));

export function sampleTrip(): Trip {
  return {
    id: crypto.randomUUID(),
    route: "میدان ونک به میدان تجریش",
    started_at: "2026-12-30T06:15:00Z",
  };
}

function report(
  number: string,
  title: string,
  index: number,
  status: Report["status"],
  priority: Report["priority"] = "NORMAL",
): Report {
  const category = categories[index];
  return {
    id: crypto.randomUUID(),
    case_number: number,
    title,
    priority,
    status,
    version: 1,
    item: { category_id: category.id, category: category.title },
    created_at: new Date(
      Date.UTC(2026, 11, 29, 14, 50) - (1028 - Number(number)) * 3600000,
    ).toISOString(),
  };
}

export const personal = [
  report("1028", "هندزفری سفید", 1, "WAITING_FOR_AGENT", "HIGH"),
  report("1016", "دسته‌کلید با بند آبی", 2, "IN_PROGRESS"),
  report("1007", "عینک آفتابی مشکی", 3, "CLOSED"),
];

export const queue = [
  personal[0],
  report("994", "کارت بانکی", 4, "WAITING_FOR_AGENT", "URGENT"),
  report("982", "کیف پول سرمه‌ای", 0, "WAITING_FOR_AGENT"),
  report("961", "ساعت مچی نقره‌ای", 5, "WAITING_FOR_AGENT"),
  report("946", "شارژر تلفن همراه", 1, "WAITING_FOR_AGENT"),
];
