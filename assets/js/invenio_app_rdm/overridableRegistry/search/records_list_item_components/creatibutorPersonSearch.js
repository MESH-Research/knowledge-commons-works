/**
 * Build a person-resolving search `q` value for a creatibutor.
 *
 * Prefers `user:` when a KC username identifier is present so the query
 * hits resolve-first person aliases; otherwise uses `author:"name"`.
 *
 * @param {{ name?: string, identifiers?: { scheme: string, identifier: string }[] }} personOrOrg
 * @returns {string} Lucene `q` fragment (alias form).
 */
export function creatibutorPersonSearchQuery(personOrOrg) {
  const identifiers = personOrOrg?.identifiers || [];
  const usernameId = identifiers.find(
    (id) => id.scheme === "kc_username" || id.scheme === "hc_username"
  );
  if (usernameId?.identifier) {
    return `user:${usernameId.identifier}`;
  }
  const name = personOrOrg?.name || "";
  return `author:"${name}"`;
}
