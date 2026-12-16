/*
 * This file is part of Knowledge Commons Works.
 * Copyright (C) 2026 Mesh Research.
 */

import { i18next } from "@translations/kcworks/i18next";

const locale = i18next.language || "en";

const formatter = new Intl.NumberFormat(locale, {
  maximumFractionalDigits: 2,
  minimumFractionalDigits: 1,
});

/**
 * Format a value in gigabytes for display.
 *
 * Whole multiples of 1024 GB are shown as TB; otherwise as GB.
 *
 * @param {number|string|null|undefined} sizeGb
 * @returns {string|null} Formatted number with label, or `null` if the value is not usable.
 */
export function formatSizeGb(sizeGb) {
  const n = Number(sizeGb);
  if (!Number.isFinite(n) || n < 0) return null;
  if (n >= 1024) {
    return `${formatter.format(n / 1024)} TB`;
  }
  return `${formatter.format(n)} GB`;
}

/**
 * Format a number in bytes for display.
 *
 * @param {number|string|null|undefined} sizeBytes
 * @returns {string|null} Formatted number with label or `null` if the value is not usable.
 */
export function formatSizeBytes(sizeBytes) {
  const n = Number(sizeBytes);
  if (!Number.isFinite(n) || n < 0) return null;
  if (n >= 1024) {
    const nKB = n / 1024;
    if (nKB >= 1024) {
      const nMB = nKB / 1024;
      if (nMB >= 1024) {
        const nGB = nMB / 1024;
        if (nGB >= 1024) {
          const nTB = nGB / 1024;
          return `${formatter.format(nTB)} TB`;
        }
        return `${formatter.format(nMB)} GB`;
      }
      return `${formatter.format(nMB)} MB`;
    }
    return `${formatter.format(nKB)} KB`;
  }
  return `${formatter.format(n)} Bytes`;
}
