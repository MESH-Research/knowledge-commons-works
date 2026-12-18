// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

import React from "react";
import { Icon, Popup } from "semantic-ui-react";
import { i18next } from "@translations/invenio_app_rdm/i18next";

/**
 * Simple icon link with a hover tooltip that opens a Globus URL in a new tab.
 *
 * @param {object} props
 * @param {string} props.href External URL.
 * @param {string} [props.ariaLabel] Accessible label and tooltip content.
 * @param {string} [props.icon="external alternate"] Semantic UI icon name.
 * @param {string} [props.className=""] Optional CSS class name for the anchor.
 * @param {string} [props.size] Optional Semantic UI icon size (e.g. `"small"`).
 */
const GlobusExternalLinkButton = ({
  href,
  ariaLabel,
  icon = "external alternate",
  className = "",
  size,
}) => {
  const label = ariaLabel || i18next.t("Open in Globus");
  return (
    <Popup
      content={label}
      trigger={
        <a
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          className={!!className ? className : "ml-5"}
          aria-label={label}
          onClick={(e) => e.stopPropagation()}
        >
          <Icon name={icon} color="blue" size={size} />
        </a>
      }
    />
  );
};

export { GlobusExternalLinkButton };
