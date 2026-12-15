import { creatibutorPersonSearchQuery } from "./creatibutorPersonSearch";

describe("creatibutorPersonSearchQuery", () => {
  it("prefers kc_username for user: alias", () => {
    expect(
      creatibutorPersonSearchQuery({
        name: "Doe, Jane",
        identifiers: [{ scheme: "kc_username", identifier: "jdoe" }],
      })
    ).toBe("user:jdoe");
  });

  it("accepts hc_username as KC username scheme", () => {
    expect(
      creatibutorPersonSearchQuery({
        name: "Doe, Jane",
        identifiers: [{ scheme: "hc_username", identifier: "jdoe" }],
      })
    ).toBe("user:jdoe");
  });

  it("falls back to author: name phrase", () => {
    expect(
      creatibutorPersonSearchQuery({
        name: "Doe, Jane",
        identifiers: [{ scheme: "orcid", identifier: "0000-0001-2345-6789" }],
      })
    ).toBe('author:"Doe, Jane"');
  });

  it("handles missing identifiers", () => {
    expect(creatibutorPersonSearchQuery({ name: "Anon" })).toBe('author:"Anon"');
  });
});
