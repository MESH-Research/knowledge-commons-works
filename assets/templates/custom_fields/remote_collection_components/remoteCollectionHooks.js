import React, { useCallback, useEffect, useState } from "react";
import apiClient from "@js/kcworks/utils/apiClient";
import { getIn, useFormikContext } from "formik";

import {
  EDITING_STEP,
  isGcpHostSentinel,
  isGlobusAuthRequired,
  isGlobusConsentRequired,
  kcworksAuthStartURL,
} from "./common";

const useGlobusTokenFetch = () => {
  const [hasToken, setHasToken] = useState(false);
  const [endpoints, setEndpoints] = useState([]);
  const [loadingInitial, setLoadingInitial] = useState(true);

  useEffect(() => {
    let cancelled = false;

    apiClient
      .get("/api/globus/endpoints")
      .then((response) => {
        if (cancelled) {
          return;
        }
        setHasToken(true);
        setEndpoints(response.data.endpoints || []);
        console.log("raw response", response.data.endpoints);
      })
      .catch(() => {
        if (!cancelled) {
          setHasToken(false);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoadingInitial(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return { endpoints, hasToken, loadingInitial, setEndpoints, setHasToken };
};

const useGlobusRootFiles = (selectedMappedCollection, setHasToken, setSelectedFolder) => {
  const [rootFiles, setRootFiles] = useState([]);
  const [loadingTree, setLoadingTree] = useState(false);
  const [treeError, setTreeError] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");

  const fetchRootFiles = useCallback(
    async (endpointId) => {
      if (!endpointId) {
        return;
      }
      setLoadingTree(true);
      setTreeError(null);
      try {
        const response = await apiClient.get(`/api/globus/ls/${endpointId}`, {
          params: { path: "/" },
        });
        setRootFiles(response.data);
      } catch (err) {
        console.error("Failed to fetch root files for selected endpoint:", err);
        const code = err.response?.data?.code;
        if (isGlobusAuthRequired(err)) {
          // Missing/expired Globus link or bearer — show reconnect CTA.
          setHasToken(false);
        } else if (code === "globus_forbidden") {
          setTreeError(
            err.response?.data?.message ||
              "You do not have permission to list this collection in Globus."
          );
        } else if (
          code === "globus_client_error" ||
          code === "globus_request_failed" ||
          code === "provider_error"
        ) {
          setTreeError(
            err.response?.data?.message || "Failed to load directory contents from Globus."
          );
          console.log("finished setting tree error");
        } else if (err.response?.status === 401 && !code) {
          // Session / @login_required — not a Globus reconnect signal.
          setTreeError("Your KCWorks session has expired. Please sign in again.");
        } else {
          setTreeError("Failed to load directory contents. You may not have permission.");
        }
      } finally {
        setLoadingTree(false);
      }
    },
    [setHasToken]
  );

  useEffect(() => {
    if (!selectedMappedCollection) {
      return;
    }
    setSelectedFolder(null);
    setSearchQuery("");
    fetchRootFiles(selectedMappedCollection);
  }, [selectedMappedCollection, fetchRootFiles, setSelectedFolder]);

  return {
    rootFiles,
    loadingTree,
    treeError,
    searchQuery,
    setSearchQuery,
    fetchRootFiles,
  };
};

/**
 * Fetch mapped collections for a selected GCS host and merge into endpoints.
 *
 * @param {string} selectedHostEndpoint
 * @param {Function} setEndpoints
 * @param {Function} setHasToken
 * @returns {{ loadingHostCollections: boolean, hostCollectionsError: string|null }}
 */
const useGlobusHostCollections = (selectedHostEndpoint, setEndpoints, setHasToken) => {
  const [loadingHostCollections, setLoadingHostCollections] = useState(false);
  const [hostCollectionsError, setHostCollectionsError] = useState(null);

  useEffect(() => {
    // GCP collections come from the initial endpoints list; no host UUID to query.
    if (!selectedHostEndpoint || isGcpHostSentinel(selectedHostEndpoint) || !setEndpoints) {
      return undefined;
    }
    let cancelled = false;
    setLoadingHostCollections(true);
    setHostCollectionsError(null);

    apiClient
      .get(`/api/globus/hosts/${selectedHostEndpoint}/collections`)
      .then((response) => {
        if (cancelled) {
          return;
        }
        const collections = response.data?.collections || [];
        setEndpoints((prev) => {
          const next = [...prev];
          collections.forEach((collection) => {
            const idx = next.findIndex((ep) => ep.id === collection.id);
            if (idx >= 0) {
              next[idx] = { ...collection, ...next[idx] };
            } else {
              next.push(collection);
            }
          });
          return next;
        });
        if (collections.length === 0) {
          setHostCollectionsError(
            "You do not appear to have access to any collections on this server."
          );
        }
      })
      .catch((err) => {
        if (cancelled) {
          return;
        }
        if (isGlobusAuthRequired(err)) {
          setHasToken(false);
          return;
        }
        if (isGlobusConsentRequired(err)) {
          const nextUrl = window.location.pathname + window.location.search;
          window.location.assign(
            kcworksAuthStartURL(
              nextUrl,
              {
                hostId: err.response?.data?.host_id || selectedHostEndpoint,
                mappedCollectionId: err.response?.data?.mapped_collection_id,
              },
              true
            )
          );
          return;
        }
        const message = err.response?.data?.message;
        if (err.response?.data?.code === "globus_forbidden") {
          setHostCollectionsError(
            message || "You do not have permission to manage collections on this Globus server."
          );
        } else {
          setHostCollectionsError(message || "Failed to load collections for this server.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoadingHostCollections(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [selectedHostEndpoint, setEndpoints, setHasToken]);

  return { loadingHostCollections, hostCollectionsError };
};

const useMatchedGuestCollections = (selectedMappedCollection, setHasToken) => {
  const [matchedCollections, setMatchedCollections] = useState(null);
  const [checkingCollections, setCheckingCollections] = useState(false);
  const [checkError, setCheckError] = useState(null);

  const fetchMatchedCollections = useCallback(
    async (endpointId) => {
      if (!endpointId) {
        setMatchedCollections(null);
        return;
      }
      setCheckingCollections(true);
      setCheckError(null);
      try {
        const response = await apiClient.get("/api/globus/collections/check", {
          params: { endpoint_id: endpointId },
        });
        setMatchedCollections(response.data.matches || []);
      } catch (err) {
        console.error("Failed to fetch guest collections:", err);
        if (isGlobusAuthRequired(err)) {
          setHasToken(false);
          return;
        }
        setCheckError("Failed to fetch your guest collections");
      } finally {
        setCheckingCollections(false);
      }
    },
    [setHasToken]
  );

  useEffect(() => {
    if (!selectedMappedCollection) {
      setMatchedCollections(null);
      return;
    }
    fetchMatchedCollections(selectedMappedCollection);
  }, [selectedMappedCollection, fetchMatchedCollections]);

  return {
    matchedCollections,
    checkingCollections,
    checkError,
    fetchMatchedCollections,
  };
};

/**
 * Hydrate local Globus UI state from an existing Formik field value when
 * local state is still empty (mount, or late restore e.g. localStorage).
 *
 * @param {string} fieldPath - Path to the Globus field in Formik
 * @param {object} globusState - Current local Globus UI state
 * @param {Function} setEditingStep - Setter for the collapsible editing step
 * @param {Function} updateGlobusState - Setter for nested Globus state
 * @param {object} values - Formik values
 */
const useFormikHydrate = (fieldPath, globusState, setEditingStep, updateGlobusState, values) => {
  useEffect(() => {
    if (typeof globusState !== "object" || Object.keys(globusState).length > 0) {
      return;
    }
    const initialFormikValue = getIn(values, fieldPath, null);
    if (initialFormikValue && typeof initialFormikValue === "object") {
      updateGlobusState(initialFormikValue);
      if (initialFormikValue.guest_collection_id) {
        setEditingStep(EDITING_STEP.NONE);
      } else if (initialFormikValue.mapped_collection_id) {
        setEditingStep(EDITING_STEP.GUEST);
      } else if (initialFormikValue.host_endpoint_id) {
        setEditingStep(EDITING_STEP.MAPPED);
      } else {
        setEditingStep(EDITING_STEP.HOST);
      }
    }
  }, [values]);
};

/**
 * Set empty record `files` to disabled when a globus collection value is added.
 *
 * This is to improve UI by streamlining the displayed fields when the file uploader
 * isn't needed. The user can still manually enable files again, and any prior
 * file entries will be respected.
 *
 * @param {object} globusState - Current local Globus UI state
 * @param {Function} setFieldValue - Formik functionn for field setting.
 * @param {object} values - Formik values
 *
 **/
const useFormikFilesDisable = (globusState, setFieldValue, values) => {
  useEffect(() => {
    if (Object.keys(globusState).length !== 0 && !getIn(values, "files.entries")) {
      setFieldValue("files.enabled", false);
    }
  }, [globusState]);
};

/**
 * Keep Formik field updated with current widget values.
 *
 * @param {string} fieldPath - the formik field's dot-separated path
 * @param {Function} setEditingStep - setter to update the UI editing state
 *
 * @returns {object} an object containing a function for updating the Formik field value
 *
 **/
const useGlobusFormikSync = (fieldPath, setEditingStep) => {
  const { values, setFieldValue } = useFormikContext();
  const [globusState, setGlobusState] = useState({});
  // watching for internal state changes and syncing them OUT to Formik
  useEffect(() => {
    if (Object.keys(globusState).length > 0) {
      setFieldValue(fieldPath, globusState);
    }
  }, [globusState, fieldPath, setFieldValue]);

  // helper function to safely update our internal React state
  const updateGlobusState = (newData) => {
    setGlobusState((prevState) => ({ ...prevState, ...newData }));
  };

  useFormikHydrate(fieldPath, globusState, setEditingStep, updateGlobusState, values);
  useFormikFilesDisable(globusState, setFieldValue, values);

  return { globusState, updateGlobusState };
};

export {
  useFormikFilesDisable,
  useFormikHydrate,
  useGlobusFormikSync,
  useGlobusHostCollections,
  useGlobusTokenFetch,
  useGlobusRootFiles,
  useMatchedGuestCollections,
};
