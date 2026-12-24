// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

import React, { useState } from "react";
import { Button, Form, Grid, Icon, Input, Label, Message, Popup } from "semantic-ui-react";
import { i18next } from "@translations/invenio_app_rdm/i18next";
import { Trans } from "react-i18next";
import apiClient from "@js/kcworks/utils/apiClient";

import {
  EDITING_STEP,
  globusConsoleEndpointUrl,
  globusFileManagerUrl,
  isGcpHostSentinel,
  isGlobusAuthRequired,
  isGlobusConsentRequired,
  kcworksAuthStartURL,
} from "./common";
import { GlobusExternalLinkButton } from "./GlobusExternalLinkButton";

/**
 * Inline "experimental" label with a tooltip inviting testers.
 *
 * @param {object} props
 * @param {string} [props.className=""] Optional extra CSS classes (e.g. `"absolute-offset-right"`).
 * @returns {JSX.Element}
 */
const ExperimentalBadge = ({ className = "" }) => (
  <Popup
    hoverable
    on={["hover", "click", "focus"]}
    position="top center"
    wide
    content={
      <p>
        {i18next.t(
          "This feature is experimental. We are looking for users with Globus data collections to help us test it! If that's you, contact"
        )}{" "}
        <a href="mailto:hello@hcommons.org">hello@hcommons.org</a>.
      </p>
    }
    trigger={
      <Label
        as="span"
        tabIndex={0}
        className={`transparent borderless nowrap globus-experimental-badge ${className}`.trim()}
        onClick={(e) => e.stopPropagation()}
      >
        <Icon name="exclamation triangle" color="yellow" />
        {i18next.t("experimental")}
      </Label>
    }
  />
);

const AccessWarningBadge = ({ host, className = "" }) => {
  console.log("host", host.docs_url);
  return (
    <Popup
      hoverable
      on={["hover", "click", "focus"]}
      position="top center"
      wide
      content={
        <p>
          <Trans
            defaults={host.access_denied_message}
            values={{
              docs_url: host.docs_url,
            }}
            components={{
              docsLink: <a href={host.docs_url} target="_blank" rel="noopener noreferrer" />,
            }}
          />
        </p>
      }
      trigger={
        <Label
          as="span"
          tabIndex={0}
          className={`transparent borderless nowrap globus-access-warning-badge ${className}`.trim()}
          onClick={(e) => e.stopPropagation()}
        >
          <Icon name="exclamation triangle" />
          {i18next.t(host.access_denied_label)}
        </Label>
      }
    />
  );
};

/**
 * Merge a resolve-API payload into the local endpoints list for labels/links.
 *
 * @param {object[]} endpoints
 * @param {object} resolved
 * @returns {object[]}
 */
const mergeResolvedEndpoint = (endpoints, resolved) => {
  const next = [...endpoints];
  const upsert = (entry) => {
    if (!entry?.id) {
      return;
    }
    const idx = next.findIndex((ep) => ep.id === entry.id);
    if (idx >= 0) {
      next[idx] = { ...next[idx], ...entry };
    } else {
      next.push(entry);
    }
  };

  if (resolved.kind === "mapped" || resolved.mapped_collection_id) {
    const hostId = resolved.host_endpoint_id;
    const isGuestResolve = resolved.kind === "guest";
    // Guest resolve carries mapped_collection_id; do not stamp guest entity_type
    // onto the parent mapped collection row.
    let mappedEntityType = resolved.entity_type;
    if (isGuestResolve) {
      mappedEntityType =
        resolved.entity_type === "GCP_guest_collection"
          ? "GCP_mapped_collection"
          : "GCSv5_mapped_collection";
    }
    upsert({
      id: isGuestResolve
        ? resolved.mapped_collection_id
        : resolved.mapped_collection_id || resolved.id,
      display_name: resolved.mapped_display_name || resolved.display_name,
      entity_type: mappedEntityType,
      // Do not store the GCP sentinel as a parent host UUID on the collection.
      non_functional_endpoint_id: isGcpHostSentinel(hostId) ? null : hostId,
      non_functional_endpoint_display_name: isGcpHostSentinel(hostId)
        ? null
        : resolved.host_display_name,
      domain: resolved.domain,
    });
  }
  if (resolved.kind === "guest" && resolved.guest_collection_id) {
    const hostId = resolved.host_endpoint_id;
    upsert({
      id: resolved.guest_collection_id,
      display_name: resolved.guest_display_name || resolved.display_name,
      entity_type: resolved.entity_type,
      mapped_collection_id: resolved.mapped_collection_id,
      non_functional_endpoint_id: isGcpHostSentinel(hostId) ? null : hostId,
      non_functional_endpoint_display_name: isGcpHostSentinel(hostId)
        ? null
        : resolved.host_display_name,
    });
  }
  if (
    resolved.kind === "host" &&
    resolved.host_endpoint_id &&
    !isGcpHostSentinel(resolved.host_endpoint_id)
  ) {
    // Host rows are derived from collections; keep a stub mapped entry only if
    // we already have mapped id. Host display is carried via non_functional_*.
    upsert({
      id: resolved.host_endpoint_id,
      display_name: resolved.host_display_name || resolved.display_name,
      entity_type: "GCSv5_endpoint",
      non_functional_endpoint_id: resolved.host_endpoint_id,
      non_functional_endpoint_display_name: resolved.host_display_name || resolved.display_name,
      domain: resolved.domain,
    });
  }
  return next;
};

/**
 * Redirect the browser to scoped Globus consent.
 *
 * @param {string} [hostId]
 * @param {string} [mappedCollectionId]
 */
const redirectForConsent = (hostId, mappedCollectionId) => {
  const nextUrl = window.location.pathname + window.location.search;
  window.location.assign(
    kcworksAuthStartURL(
      nextUrl,
      {
        hostId,
        mappedCollectionId,
      },
      true
    )
  );
};

/**
 * Apply a successful resolve payload to Formik + editing step.
 *
 * @param {object} resolved
 * @param {object} handlers
 */
const applyResolvedIdentifier = (resolved, handlers) => {
  const { updateGlobusState, setEditingStep, setSelectedFolder, setEndpoints, endpoints } =
    handlers;

  setEndpoints(mergeResolvedEndpoint(endpoints, resolved));
  setSelectedFolder(null);

  if (resolved.kind === "guest") {
    updateGlobusState({
      host_endpoint_id: resolved.host_endpoint_id || "",
      mapped_collection_id: resolved.mapped_collection_id || "",
      guest_collection_id: resolved.guest_collection_id || resolved.id || "",
    });
    setEditingStep(EDITING_STEP.NONE);
    return;
  }

  if (resolved.kind === "mapped") {
    updateGlobusState({
      host_endpoint_id: resolved.host_endpoint_id || "",
      mapped_collection_id: resolved.mapped_collection_id || resolved.id || "",
      guest_collection_id: "",
    });
    setEditingStep(EDITING_STEP.GUEST);
    if (resolved.needs_gcs_consent && !isGcpHostSentinel(resolved.host_endpoint_id)) {
      redirectForConsent(resolved.host_endpoint_id, resolved.mapped_collection_id || resolved.id);
    }
    return;
  }

  // host
  updateGlobusState({
    host_endpoint_id: resolved.host_endpoint_id || resolved.id || "",
    mapped_collection_id: "",
    guest_collection_id: "",
  });
  setEditingStep(EDITING_STEP.MAPPED);
  if (resolved.needs_gcs_consent && !isGcpHostSentinel(resolved.host_endpoint_id)) {
    redirectForConsent(resolved.host_endpoint_id || resolved.id, null);
  }
};

const ServerSelector = ({
  editingStep,
  serverEndpoints,
  selectedGuestCollection,
  selectedHostEndpoint,
  updateGlobusState,
  setEditingStep,
  setSelectedFolder,
  endpoints = [],
  setEndpoints,
  setHasToken,
}) => {
  const [identifier, setIdentifier] = useState("");
  const [resolving, setResolving] = useState(false);
  const [resolveError, setResolveError] = useState(null);

  const handleChange = (serverId) => {
    updateGlobusState({
      host_endpoint_id: serverId,
      mapped_collection_id: "",
      guest_collection_id: "",
    });
    setEditingStep(EDITING_STEP.MAPPED);
    setSelectedFolder(null);
  };

  const handleResolve = async () => {
    const trimmed = identifier.trim();
    if (!trimmed || !setEndpoints) {
      return;
    }
    setResolving(true);
    setResolveError(null);
    try {
      const response = await apiClient.post("/api/globus/collections/resolve", {
        identifier: trimmed,
      });
      applyResolvedIdentifier(response.data, {
        updateGlobusState,
        setEditingStep,
        setSelectedFolder,
        setEndpoints,
        endpoints,
      });
      setIdentifier("");
    } catch (err) {
      if (isGlobusAuthRequired(err) && setHasToken) {
        setHasToken(false);
        return;
      }
      if (isGlobusConsentRequired(err)) {
        redirectForConsent(err.response?.data?.host_id, err.response?.data?.mapped_collection_id);
        return;
      }
      const code = err.response?.data?.code;
      const message = err.response?.data?.message;
      if (code === "globus_forbidden") {
        setResolveError(
          message ||
            i18next.t("You do not have permission to use this Globus endpoint or collection.")
        );
      } else if (err.response?.status === 404 || code === "globus_client_error") {
        setResolveError(
          message || i18next.t("We could not find a Globus endpoint or collection with that ID.")
        );
      } else {
        setResolveError(
          message || i18next.t("Could not look up that Globus ID. Please try again.")
        );
      }
    } finally {
      setResolving(false);
    }
  };

  return !selectedHostEndpoint || editingStep === EDITING_STEP.HOST ? (
    <Form as="div" className="ml-10">
      <Form.Field className="ui header">{i18next.t("Select your Globus server")}</Form.Field>
      {serverEndpoints.length > 0 ? (
        <Button.Group vertical>
          {serverEndpoints.map((host) => {
            const isDisabled = host.server_access === "disabled";
            const showAccessWarning = Boolean(isDisabled && host.access_denied_message);
            const isGcp = host.isGCP || isGcpHostSentinel(host.id);
            return (
              <div key={host.id} className="mb-5">
                <Button
                  id={`radio-host-${host.id}`}
                  className={`ml-0 text-align-left${isGcp ? " relative" : ""}`}
                  icon
                  labelPosition="left"
                  basic
                  name={`server-selector`}
                  value={host.id}
                  disabled={isDisabled}
                  onClick={() => {
                    if (!isDisabled) {
                      handleChange(host.id);
                    }
                  }}
                >
                  <Icon name={isGcp ? "user" : "database"} />
                  {host.display_name}
                </Button>

                {showAccessWarning ? (
                  <AccessWarningBadge host={host} className="absolute-offset-right ml-10" />
                ) : null}
                {isGcp ? <ExperimentalBadge className="absolute-offset-right ml-10" /> : null}
              </div>
            );
          })}
        </Button.Group>
      ) : (
        <Message info>
          {i18next.t("We couldn't find a server for which you have permissions.")}
        </Message>
      )}

      <Form.Field className="mt-15">
        <label>{i18next.t("Or enter a Globus endpoint or collection ID")}</label>
        <div className="flex align-items-center">
          <Input
            action={{
              content: i18next.t("Use"),
              onClick: handleResolve,
              loading: resolving,
              disabled: resolving || !identifier.trim(),
              type: "button",
            }}
            placeholder={i18next.t("Globus UUID")}
            value={identifier}
            onChange={(e, { value }) => setIdentifier(value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                handleResolve();
              }
            }}
          />
          <ExperimentalBadge className="ml-10" />
        </div>
      </Form.Field>
      {resolveError ? (
        <Message negative className="mt-5">
          {resolveError}
        </Message>
      ) : null}
    </Form>
  ) : (
    <SelectedServer
      {...{
        hostEndpoints: serverEndpoints,
        selectedGuestCollection,
        selectedHostEndpoint,
        setEditingStep,
        updateGlobusState,
      }}
    />
  );
};

const SelectedServer = ({
  hostEndpoints,
  selectedGuestCollection,
  selectedHostEndpoint,
  setEditingStep,
  updateGlobusState,
}) => {
  const clearGlobusState = () => {
    updateGlobusState({
      host_endpoint_id: "",
      mapped_collection_id: "",
      guest_collection_id: "",
    });
  };
  const selected = hostEndpoints.find((h) => h.id === selectedHostEndpoint);
  const isGcp = selected?.isGCP || isGcpHostSentinel(selectedHostEndpoint);
  const portalHref = selected?.portal_url || null;
  const fileManagerHref =
    selected?.portal_url && selected?.mapped_collection_id
      ? globusFileManagerUrl(selected.mapped_collection_id, "/", selected.domain)
      : null;
  // GCP has no real host UUID for the Globus console.
  const consoleHref =
    isGcp || portalHref ? null : globusConsoleEndpointUrl(selectedHostEndpoint, selected?.domain);
  const effectiveLabelWidth = selectedGuestCollection ? 3 : 2;
  return (
    <Grid.Row className="p-0 mb-5">
      <Grid.Column
        computer={effectiveLabelWidth}
        tablet={effectiveLabelWidth + 1}
        mobile={effectiveLabelWidth + 1}
      >
        <Form.Field className="mb-0 pt-5 pb-5">
          <label className="invenio-field-label mb-0">{i18next.t("Server")}</label>
        </Form.Field>
      </Grid.Column>
      <Grid.Column
        computer={14 - effectiveLabelWidth}
        tablet={14 - effectiveLabelWidth - 1}
        mobile={14 - effectiveLabelWidth - 1}
        className="pl-0"
      >
        <Form.Field className="mb-0 pt-5 pb-5">
          <span className="rel-mr-1">{selected?.display_name || selectedHostEndpoint}</span>
          {portalHref ? (
            <GlobusExternalLinkButton
              href={portalHref}
              ariaLabel={i18next.t("Open Data Hub Portal")}
              icon="home"
            />
          ) : null}
          {fileManagerHref ? (
            <GlobusExternalLinkButton
              href={fileManagerHref}
              ariaLabel={i18next.t("Open in Globus File Manager")}
            />
          ) : null}
          {consoleHref ? <GlobusExternalLinkButton href={consoleHref} /> : null}
        </Form.Field>
      </Grid.Column>
      <Grid.Column computer="2" tablet="2" mobile="2">
        <Form.Field className="right floated mb-0">
          <Button
            size="mini"
            type="button"
            icon="close"
            negative
            onClick={() => {
              setEditingStep(EDITING_STEP.HOST);
              clearGlobusState();
            }}
            aria-label={i18next.t("Change")}
          />
        </Form.Field>
      </Grid.Column>
    </Grid.Row>
  );
};

export { ServerSelector };
