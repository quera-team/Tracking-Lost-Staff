import type { Trip } from "./contracts";
import { ServiceError } from "./contracts";

// TODO(#33, D-001): bind the category source and TripSummary projection once confirmed.
export const categoryPath = import.meta.env.VITE_CATEGORY_PATH ?? "";
export function projectTrip(trip: Trip): Trip {
  if (
    !trip ||
    typeof trip.id !== "string" ||
    !trip.id ||
    typeof trip.route !== "string" ||
    !trip.route ||
    typeof trip.started_at !== "string" ||
    !Number.isFinite(Date.parse(trip.started_at))
  )
    throw new ServiceError("UNAVAILABLE");
  return { id: trip.id, route: trip.route, started_at: trip.started_at };
}

const descriptionLimit = Number(import.meta.env.VITE_DESCRIPTION_LIMIT);
export const settings = {
  tripRequired: import.meta.env.VITE_TRIP_REQUIRED !== "false",
  descriptionLimit:
    Number.isSafeInteger(descriptionLimit) && descriptionLimit > 0 ? descriptionLimit : undefined,
};
