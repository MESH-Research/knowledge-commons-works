import React, { useEffect, useState } from "react";
import { Form, Grid } from "semantic-ui-react";
import { FieldGroupLabel } from "@js/invenio_modular_deposit_form/field_components/patched/input_controls/FieldGroupLabel";
import { i18next } from "@translations/invenio_app_rdm/i18next";

import {
  EDITING_STEP,
  GCP_HOST_DISPLAY_NAME,
  GCP_HOST_SENTINEL,
  isGcpHostSentinel,
  isGcpMappedCollection,
} from "./remote_collection_components/common";
import { GuestCollectionUI } from "./remote_collection_components/GuestCollectionUI";
import { MappedCollectionSelector } from "./remote_collection_components/MappedCollectionSelector";
import {
  useGlobusFormikSync,
  useGlobusHostCollections,
  useGlobusTokenFetch,
  useGlobusRootFiles,
  useMatchedGuestCollections,
} from "./remote_collection_components/remoteCollectionHooks";
import { ServerSelector } from "./remote_collection_components/ServerSelector";

const GlobusLoginButton = () => {
  const currentURL = window.location.pathname + window.location.search;
  const nextUrl = encodeURIComponent(currentURL);
  return (
    <>
      <div className="description">
        {i18next.t("You must connect your Globus account to link a dataset to this record.")}
      </div>
      <a href={`/globus/login/start?next=${nextUrl}`} className="ui primary button">
        Log in with Globus
      </a>
    </>
  );
};

/**
 * Rank server_access so the most restrictive wins when merging collections.
 * @param {string|undefined} access
 * @returns {number}
 */
const serverAccessRank = (access) => {
  if (access === "hidden") {
    return 2;
  }
  if (access === "disabled") {
    return 1;
  }
  return 0;
};

/**
 * Build unique host/server rows from mapped/guest endpoint records.
 *
 * GCP mapped collections are grouped under a single "Globus Connect Personal"
 * sentinel host rather than each appearing as its own server.
 *
 * @param {object[]} endpoints
 * @returns {object[]}
 */
const assembleServerEndpoints = (endpoints) => {
  const hostEndpoints = [];
  const hostMap = new Map();
  let hasGcpMapped = false;

  endpoints.forEach((ep) => {
    if (ep.server_access === "hidden") {
      return;
    }
    if (isGcpMappedCollection(ep)) {
      hasGcpMapped = true;
      return;
    }
    const hostId = ep.non_functional_endpoint_id;
    const hostName = ep.non_functional_endpoint_display_name || "Unknown Server";

    if (!hostId) {
      return;
    }

    const existing = hostMap.get(hostId);
    if (!existing) {
      const host = {
        id: hostId,
        display_name: hostName,
        isGCP: false,
        domain: ep.domain,
        server_access: ep.server_access || "enabled",
        access_denied_message: ep.access_denied_message,
      };
      hostMap.set(hostId, host);
      hostEndpoints.push(host);
    } else {
      if (!existing.domain && ep.domain) {
        existing.domain = ep.domain;
      }
      if (serverAccessRank(ep.server_access) > serverAccessRank(existing.server_access)) {
        existing.server_access = ep.server_access;
        existing.access_denied_message =
          ep.access_denied_message || existing.access_denied_message;
      } else if (!existing.access_denied_message && ep.access_denied_message) {
        existing.access_denied_message = ep.access_denied_message;
      }
    }
  });

  if (hasGcpMapped) {
    hostEndpoints.push({
      id: GCP_HOST_SENTINEL,
      display_name: GCP_HOST_DISPLAY_NAME,
      isGCP: true,
      server_access: "enabled",
    });
  }

  return hostEndpoints.filter((host) => host.server_access !== "hidden");
};

/**
 * Formik field component for custom_fields.kcr:remote_data_collection
 * @param {object} props - The React component properties
 * @param {string} props.fieldPath - The formik field path for the current field
 * @param {string} props.description - Description to be displayed with the field widget (above)
 * @param {string} props.helpText - Help text to be displayed with the field widget (below)
 * @param {string} props.label - Field label
 * @param {string} props.labelIcon - The icon to accompany the field label
 * @returns {JSX.Element} The rendered RemoteDataCollectionField element
 *
 **/
const RemoteDataCollectionField = ({
  fieldPath,
  description = i18next.t("Link an existing Globus data collection or create a new one."),
  helpText = "",
  label = i18next.t("Big Data Collection"),
  labelIcon = "database",
}) => {
  const { endpoints, hasToken, loadingInitial, setEndpoints, setHasToken } =
    useGlobusTokenFetch();
  console.log("endpoints", endpoints);
  console.log("hasToken", hasToken);
  // Default to HOST; hydrate sets NONE once Formik already has a linked collection
  // (including late localStorage restore after this state has initialized).
  const [editingStep, setEditingStep] = useState(EDITING_STEP.HOST);
  const { globusState, updateGlobusState } = useGlobusFormikSync(fieldPath, setEditingStep);

  const selectedHostEndpoint = globusState.host_endpoint_id || "";
  const selectedMappedCollection = globusState.mapped_collection_id || "";
  const selectedGuestCollection = globusState.guest_collection_id || "";
  const [selectedFolder, setSelectedFolder] = useState(null); // selected for UI purposes, not in formik
  const [activeTab, setActiveTab] = useState("existingGuest"); // tab of the guest collection UI
  const [isPublic, setIsPublic] = useState(false);
  const [bucketName, setBucketName] = useState("");

  // Migrate drafts that stored a GCP collection UUID as host_endpoint_id.
  useEffect(() => {
    if (!endpoints.length || !selectedHostEndpoint || isGcpHostSentinel(selectedHostEndpoint)) {
      return;
    }
    const gcpMatch = endpoints.find(
      (ep) => isGcpMappedCollection(ep) && ep.id === selectedHostEndpoint
    );
    if (!gcpMatch) {
      return;
    }
    const patch = { host_endpoint_id: GCP_HOST_SENTINEL };
    if (!selectedMappedCollection) {
      patch.mapped_collection_id = selectedHostEndpoint;
      setEditingStep(EDITING_STEP.GUEST);
    }
    updateGlobusState(patch);
  }, [endpoints, selectedHostEndpoint, selectedMappedCollection, updateGlobusState]);

  // Keep these at the field root so collapsing the mapped-collection step
  // (unmounting CollectionSelector) does not drop tree/guest/tab draft state.
  const { rootFiles, loadingTree, treeError, searchQuery, setSearchQuery, fetchRootFiles } =
    useGlobusRootFiles(selectedMappedCollection, setHasToken, setSelectedFolder);
  const { matchedCollections, checkingCollections, checkError, fetchMatchedCollections } =
    useMatchedGuestCollections(selectedMappedCollection, setHasToken);
  const { loadingHostCollections, hostCollectionsError } = useGlobusHostCollections(
    selectedHostEndpoint,
    setEndpoints,
    setHasToken
  );
  console.log("finished calling hooks; selectedMappedCollection ", selectedMappedCollection);
  console.log("hasToken ", hasToken);

  const currentEndpoint = endpoints.find((ep) => ep.id === selectedMappedCollection);
  const serverEndpoints = assembleServerEndpoints(endpoints);
  const selectedServer = serverEndpoints.find((s) => s.id === selectedHostEndpoint);
  const globusAppDomain = currentEndpoint?.domain || selectedServer?.domain;

  console.log("hasToken ", hasToken);
  return (
    <Form.Field>
      <FieldGroupLabel icon={labelIcon} label={label} />
      <div className={`${fieldPath} description`}>{description}</div>
      {loadingInitial ? (
        <div className="ui active centered inline loader"></div>
      ) : !hasToken ? (
        <GlobusLoginButton {...{ fieldPath, label, labelIcon }} />
      ) : (
        <Grid relaxed className="field mb-20">
          <ServerSelector
            {...{
              editingStep,
              endpoints,
              serverEndpoints,
              selectedHostEndpoint,
              setEndpoints,
              setHasToken,
              updateGlobusState,
              setEditingStep,
              setSelectedFolder,
            }}
          />

          {/* 1. MAPPED COLLECTION SELECTOR (COLLAPSIBLE) */}
          {selectedHostEndpoint && editingStep !== EDITING_STEP.HOST && (
            <>
              <MappedCollectionSelector
                {...{
                  editingStep,
                  endpoints,
                  globusAppDomain,
                  hostCollectionsError,
                  loadingHostCollections,
                  selectedHostEndpoint,
                  selectedMappedCollection,
                  setSelectedFolder,
                  setEditingStep,
                  updateGlobusState,
                }}
              />
              {selectedMappedCollection && editingStep !== EDITING_STEP.MAPPED && (
                <GuestCollectionUI
                  {...{
                    activeTab,
                    bucketName,
                    checkingCollections,
                    checkError,
                    currentEndpoint,
                    editingStep,
                    fetchMatchedCollections,
                    fetchRootFiles,
                    fieldPath,
                    globusAppDomain,
                    isPublic,
                    loadingTree,
                    matchedCollections,
                    rootFiles,
                    searchQuery,
                    selectedFolder,
                    selectedGuestCollection,
                    selectedMappedCollection,
                    setActiveTab,
                    setBucketName,
                    setEditingStep,
                    setHasToken,
                    setIsPublic,
                    setSearchQuery,
                    setSelectedFolder,
                    treeError,
                    updateGlobusState,
                  }}
                />
              )}
            </>
          )}
        </Grid>
      )}
    </Form.Field>
  );
};

export default RemoteDataCollectionField;
