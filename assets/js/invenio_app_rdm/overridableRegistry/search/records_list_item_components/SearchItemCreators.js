/*
 * This file is part of Knowledge Commons Works.
 *   Copyright (C) 2026 Mesh Research.
 *
 * Local copy of InvenioRDM `SearchItemCreators` from
 * `@js/invenio_app_rdm/utils` (that export is not Overridable-wrapped, so
 * callers under overridableRegistry import this file relatively instead).
 *   Copyright (C) 2021 CERN.
 *   Copyright (C) 2021 New York University.
 *   Copyright (C) 2022 data-futures.
 *   Copyright (C) 2023 Northwestern University.
 *   Copyright (C) 2024 KTH Royal Institute of Technology.
 *
 * KCWorks change: creatibutor search links use person-resolving aliases
 * (`user:` when a kc_username/hc_username identifier is present, else
 * `author:"name"`) instead of
 * `metadata.creators.person_or_org.name:"…"`. See creatibutorPersonSearch.js.
 *
 * Free software; you can redistribute and/or modify it under the terms of the
 * MIT License; see LICENSE file for more details.
 */

import _get from "lodash/get";
import React from "react";
import { i18next } from "@translations/kcworks/i18next";
import { creatibutorPersonSearchQuery } from "./creatibutorPersonSearch";

/**
 * Creatibutor name links for search result items.
 *
 * Uses person-resolving aliases (`user:` / `author:`) instead of full
 * metadata field paths.
 *
 * @param {object} props
 * @param {object[]} props.creators
 * @param {string} [props.className]
 * @param {string} [props.othersLink]
 * @returns {React.ReactNode[]}
 */
export function SearchItemCreators({ creators, className, othersLink }) {
  let spanClass = "creatibutor-wrap separated";
  className && (spanClass += ` ${className}`);

  function makeIcon(scheme, identifier, name) {
    let link = null;
    let linkTitle = null;
    let icon = null;
    let alt = "";

    switch (scheme) {
      case "orcid":
        link = `https://orcid.org/${identifier}`;
        linkTitle = i18next.t("ORCID profile");
        icon = "/static/images/orcid.svg";
        alt = i18next.t("ORCID logo");
        break;
      case "ror":
        link = `https://ror.org/${identifier}`;
        linkTitle = i18next.t("ROR profile");
        icon = "/static/images/ror-icon.svg";
        alt = i18next.t("ROR logo");
        break;
      case "gnd":
        link = `https://d-nb.info/gnd/${identifier}`;
        linkTitle = i18next.t("GND profile");
        icon = "/static/images/gnd-icon.svg";
        alt = i18next.t("GND logo");
        break;
      default:
        return null;
    }

    icon = (
      <a
        className="no-text-decoration mr-0"
        href={link}
        aria-label={`${name}: ${linkTitle}`}
        title={`${name}: ${linkTitle}`}
        key={scheme}
      >
        <img className="inline-id-icon ml-5" src={icon} alt={alt} />
      </a>
    );
    return icon;
  }

  function getIcons(creator) {
    let ids = _get(creator, "person_or_org.identifiers", []);
    let creatorName = _get(creator, "person_or_org.name", i18next.t("No name"));
    let icons = ids.map((c) => makeIcon(c.scheme, c.identifier, creatorName));
    return icons;
  }

  function getLink(creator) {
    let creatorName = _get(creator, "person_or_org.name", i18next.t("No name"));
    const q = creatibutorPersonSearchQuery(creator.person_or_org);
    let link = (
      <a
        className="creatibutor-link"
        href={`/search?q=${q}`}
        title={`${creatorName}: ${i18next.t("Search")}`}
      >
        <span className="creatibutor-name">{creatorName}</span>
      </a>
    );
    return link;
  }

  const numDisplayed = 3;
  const result = creators.slice(0, numDisplayed).map((creator) => (
    <span className={spanClass} key={creator.person_or_org.name}>
      {getLink(creator)}
      {getIcons(creator)}
    </span>
  ));

  const numExtra = creators.length - numDisplayed;
  if (0 < numExtra) {
    let text;
    if (numExtra === 1) {
      text = i18next.t("and {{count}} other", { count: numExtra });
    } else {
      text = i18next.t("and {{count}} others", { count: numExtra });
    }
    result.push(
      <span className={spanClass} key={text}>
        <a className="creatibutor-link" href={othersLink}>
          <span className="creatibutor-name">{i18next.t(text, { count: numExtra })}</span>
        </a>
      </span>
    );
  }

  return result;
}
