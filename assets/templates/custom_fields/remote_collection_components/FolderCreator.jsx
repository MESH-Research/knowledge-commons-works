// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

import React, { useEffect, useState } from "react";
import { Button, Input, Message } from "semantic-ui-react";

import { i18next } from "@translations/invenio_app_rdm/i18next";
import apiClient from "@js/kcworks/utils/apiClient";
import { isGlobusAuthRequired } from "./common";
import { GUEST_COLLECTION_TABS } from "./GuestCollectionUI";

/**
 * Provision a new root folder/bucket on a mapped collection.
 *
 * @param {object} props
 * @param {string} props.containerTerm Localized container label (e.g. Bucket).
 * @param {string} props.bucketName Current name input value.
 * @param {function} props.setBucketName Name setter.
 * @param {string} props.selectedMappedCollection Mapped collection UUID.
 * @param {function} props.fetchRootFiles Refresh root listing after create.
 * @param {function} props.setHasToken Flip top-level Globus login gate on auth failure.
 * @param {function} props.setSelectedFolder Select the new path in the tree UI.
 * @param {function} props.setActiveTab Switch guest-collection UI tab.
 * @param {function} props.updateGlobusState Patch Formik globus state.
 * @param {{enabled?: boolean, max_gb?: number, required_prefix?: string, prefix_helptext?: string}|undefined} props.subfolderCreation
 *   Endpoint config for size selection, required name prefix, and prefix helptext template.
 */
const FolderCreator = ({
  containerTerm,
  bucketName,
  setBucketName,
  selectedMappedCollection,
  fetchRootFiles,
  setHasToken,
  setSelectedFolder,
  setActiveTab,
  updateGlobusState,
  subfolderCreation,
}) => {
  const sizeEnabled = Boolean(subfolderCreation?.enabled);
  const maxGb =
    sizeEnabled && Number.isInteger(subfolderCreation?.max_gb) && subfolderCreation.max_gb > 0
      ? subfolderCreation.max_gb
      : null;
  const requiredPrefix = subfolderCreation?.required_prefix || "";
  const prefixHelptext = subfolderCreation?.prefix_helptext || "";
  const showPrefixHelptext = Boolean(requiredPrefix && prefixHelptext);
  const sizeHelptextId = "bucketSizeGbHelptext";
  const nameHelptextId = "bucketNameHelptext";
  const [sizeGb, setSizeGb] = useState(maxGb ?? "");
  const [provisionError, setProvisionError] = useState(null);
  const [isProvisioning, setIsProvisioning] = useState(false);

  useEffect(() => {
    if (maxGb != null) {
      setSizeGb(maxGb);
    }
  }, [maxGb]);

  const parsedSize = Number.parseInt(sizeGb, 10);
  const sizeValid =
    !sizeEnabled || (Number.isInteger(parsedSize) && parsedSize >= 1 && parsedSize <= maxGb);

  const handleProvision = async () => {
    if (!bucketName || !selectedMappedCollection || !sizeValid) return;
    setIsProvisioning(true);
    setProvisionError(null);

    try {
      const fullBucketName = requiredPrefix ? `${requiredPrefix}${bucketName}` : bucketName;
      const payload = {
        bucket_name: fullBucketName,
        mapped_collection_id: selectedMappedCollection,
      };
      if (sizeEnabled) {
        payload.size_gb = parsedSize;
      }

      const response = await apiClient.post("/api/globus/provision", payload);

      // store new UUIDs into Formik JSON
      updateGlobusState({
        bucket_id: response.data.bucket_id,
        guest_collection_id: response.data.guest_collection_id,
        folder_path: response.data.path,
      });

      await fetchRootFiles(selectedMappedCollection);
      setSelectedFolder(response.data.path);
      setActiveTab(GUEST_COLLECTION_TABS.EXISTING_FOLDER);
      setBucketName("");
      if (maxGb != null) {
        setSizeGb(maxGb);
      }
    } catch (err) {
      if (isGlobusAuthRequired(err)) {
        setHasToken(false);
        return;
      }
      const apiMessage = err?.response?.data?.message || err?.response?.data?.error;
      setProvisionError(
        apiMessage ||
          i18next.t(
            "Failed to create {{container}}. Please try again or contact our support team.",
            { container: containerTerm }
          )
      );
    } finally {
      setIsProvisioning(false);
    }
  };

  return (
    <div className="ui form rel-pb-1">
      <div className="field">
        <label htmlFor="bucketNameInput" className="pr-0">
          {i18next.t("New {{container}} name", { container: containerTerm.toLocaleLowerCase() })}
        </label>
        <Input
          id="bucketNameInput"
          label={requiredPrefix || undefined}
          placeholder="e.g., my-research-dataset"
          value={bucketName}
          onChange={(e) => setBucketName(e.target.value)}
          aria-describedby={showPrefixHelptext ? nameHelptextId : undefined}
        />
        {showPrefixHelptext && (
          <p id={nameHelptextId} className="helptext">
            {i18next.t(prefixHelptext, { container: containerTerm.toLocaleLowerCase() })}
          </p>
        )}
      </div>
      {sizeEnabled && maxGb != null && (
        <div className="field">
          <label htmlFor="bucketSizeGbInput">
            {i18next.t("Desired {{container}} size (in GB)", {
              container: containerTerm.toLocaleLowerCase(),
            })}
          </label>
          <Input
            id="bucketSizeGbInput"
            type="number"
            min={1}
            max={maxGb}
            step={1}
            value={sizeGb}
            onChange={(e) => setSizeGb(e.target.value)}
            aria-describedby={sizeHelptextId}
          />
          <p id={sizeHelptextId} className="helptext">
            {i18next.t("Maximum {{maxGb}} GB.", { maxGb })}
          </p>
        </div>
      )}
      {provisionError && <Message negative>{provisionError}</Message>}
      <Button
        primary
        loading={isProvisioning}
        disabled={isProvisioning || !bucketName || !sizeValid}
        onClick={handleProvision}
      >
        {i18next.t("Create new {{container}}", { container: containerTerm.toLocaleLowerCase() })}
      </Button>
    </div>
  );
};

export { FolderCreator };
