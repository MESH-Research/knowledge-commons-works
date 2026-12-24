// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

const EDITING_STEP = /** @type {const} */ ({
  HOST: "host",
  MAPPED: "mapped",
  GUEST: "guest",
  NONE: null,
});

/**
 * Synthetic Formik `host_endpoint_id` for Globus Connect Personal.
 *
 * GCP mapped collections have no real parent host; the deposit UI groups them
 * under this sentinel so they appear as mapped-collection choices.
 */
const GCP_HOST_SENTINEL = "globus_connect_personal";

/** Display label for the GCP server option. */
const GCP_HOST_DISPLAY_NAME = "Globus Connect Personal";

/** Fallback Globus Web App base URL when a server has no configured domain. */
const GLOBUS_APP_BASE_URL = "https://app.globus.org";

/**
 * Whether a host id is the GCP sentinel (not a Globus UUID).
 *
 * @param {string|undefined|null} hostId
 * @returns {boolean}
 */
const isGcpHostSentinel = (hostId) => hostId === GCP_HOST_SENTINEL;

/**
 * Whether an endpoint document is a GCP mapped collection.
 *
 * @param {object|undefined|null} ep
 * @returns {boolean}
 */
const isGcpMappedCollection = (ep) => ep?.entity_type === "GCP_mapped_collection";

const kcworksAuthStartURL = (
  next_url = "/",
  { hostId, mappedCollectionId } = {},
  autoRestore = false
) => {
  let resolvedNext = next_url;
  if (autoRestore) {
    const [path, query = ""] = next_url.split("?");
    const nextParams = new URLSearchParams(query);
    nextParams.set("autoRestore", "1");
    resolvedNext = `${path}?${nextParams.toString()}`;
  }
  const params = new URLSearchParams({ next: resolvedNext });
  if (hostId) {
    params.set("host_id", hostId);
  }
  if (mappedCollectionId) {
    params.set("mapped_collection_id", mappedCollectionId);
  }
  return `/globus/login/start?${params.toString()}`;
};

/**
 * Whether an API error is a Globus reconnect signal (`globus_auth_required`).
 *
 * @param {unknown} err Axios-style error (or similar) with `response.data.code`.
 * @returns {boolean}
 */
const isGlobusAuthRequired = (err) => err?.response?.data?.code === "globus_auth_required";

/**
 * Whether an API error is a Globus additional-consent signal.
 *
 * @param {unknown} err Axios-style error (or similar) with `response.data.code`.
 * @returns {boolean}
 */
const isGlobusConsentRequired = (err) =>
  err?.response?.data?.code === "globus_consent_required";

/**
 * Normalize a Globus app base URL (configured domain or fallback).
 *
 * @param {string} [domain] Optional configured domain (may include a trailing slash).
 * @returns {string} Base URL with no trailing slash.
 */
const resolveGlobusAppBaseUrl = (domain) => (domain || GLOBUS_APP_BASE_URL).replace(/\/+$/, "");

/**
 * Console overview URL for a Globus Connect Server host endpoint.
 *
 * @param {string} endpointId Host endpoint UUID.
 * @param {string} [domain] Configured Globus app domain for the server.
 * @returns {string}
 */
const globusConsoleEndpointUrl = (endpointId, domain) =>
  `${resolveGlobusAppBaseUrl(domain)}/console/endpoints/${endpointId}`;

/**
 * Collection overview URL in the Globus Web App.
 *
 * @param {string} collectionId Mapped or guest collection UUID.
 * @param {string} [domain] Configured Globus app domain for the server.
 * @returns {string}
 */
const globusCollectionOverviewUrl = (collectionId, domain) =>
  `${resolveGlobusAppBaseUrl(domain)}/file-manager/collections/${collectionId}/overview`;

/**
 * File Manager URL for a collection, optionally at a path.
 *
 * @param {string} collectionId Collection UUID.
 * @param {string} [path] Absolute path within the collection.
 * @param {string} [domain] Configured Globus app domain for the server.
 * @returns {string}
 */
const globusFileManagerUrl = (collectionId, path, domain) => {
  const url = `${resolveGlobusAppBaseUrl(domain)}/file-manager?origin_id=${collectionId}`;
  if (!path) {
    return url;
  }
  return `${url}&origin_path=${encodeURIComponent(path)}`;
};

export {
  EDITING_STEP,
  GCP_HOST_DISPLAY_NAME,
  GCP_HOST_SENTINEL,
  GLOBUS_APP_BASE_URL,
  globusCollectionOverviewUrl,
  globusConsoleEndpointUrl,
  globusFileManagerUrl,
  isGcpHostSentinel,
  isGcpMappedCollection,
  isGlobusAuthRequired,
  isGlobusConsentRequired,
  kcworksAuthStartURL,
  resolveGlobusAppBaseUrl,
};
