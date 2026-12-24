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
import { Button, Checkbox, Input, Message, Segment } from "semantic-ui-react";

import { i18next } from "@translations/invenio_app_rdm/i18next";
import apiClient from "@js/kcworks/utils/apiClient";

import { EDITING_STEP, isGlobusAuthRequired } from "./common";
import { GUEST_COLLECTION_TABS } from "./GuestCollectionUI";

const GuestCollectionCreator = ({
  bucketName,
  containerTerm,
  fetchMatchedCollections,
  isPublic,
  selectedFolder,
  selectedMappedCollection,
  setActiveTab,
  setBucketName,
  setEditingStep,
  setHasToken,
  setIsPublic,
  setSelectedFolder,
  updateGlobusState,
}) => {
  const [isCreatingGC, setIsCreatingGC] = useState(false);
  const [gcCreationError, setGcCreationError] = useState(null);
  console.log("in GuestCollectionCreator, selectedFolder", selectedFolder);
  console.log("in GuestCollectionCreator, selectedMappedCollection", selectedMappedCollection);

  const handleCreateGuestCollection = async () => {
    if (!bucketName || !selectedFolder || !selectedMappedCollection) return;
    setIsCreatingGC(true);
    setGcCreationError(null);

    try {
      const response = await apiClient.post("/api/globus/guest-collections/create", {
        mapped_collection_id: selectedMappedCollection,
        display_name: bucketName,
        collection_base_path: selectedFolder,
        public: isPublic,
      });

      updateGlobusState({
        guest_collection_id: response.data.guest_collection_id,
      });

      setBucketName("");
      await fetchMatchedCollections(selectedMappedCollection);
      setActiveTab(GUEST_COLLECTION_TABS.EXISTING_GUEST);
      setEditingStep(EDITING_STEP.NONE);
    } catch (err) {
      if (isGlobusAuthRequired(err)) {
        setHasToken(false);
        return;
      }
      setGcCreationError(
        err.response?.data?.message ||
          err.response?.data?.error ||
          "Failed to create Guest Collection."
      );
    } finally {
      setIsCreatingGC(false);
    }
  };

  return (
    <div className="floating-overlay">
      <Segment raised className="high m-0 rel-mb-1 v-scrolling" style={{ flex: 1 }}>
        <div className="flex justify-space-between align-items-center">
          <h5 className="ui header m-0">
            {i18next.t("Creating a guest collection to share the folder")}
          </h5>
          <Button size="mini" basic onClick={() => setSelectedFolder(null)}>
            Cancel
          </Button>
        </div>
        <div className="rel-mb-1 rel-pl-1">
          <code>{selectedFolder}</code>
        </div>
        <div className="field">
          <label htmlFor="newGuestCollectionName">{i18next.t("Guest collection name")}</label>
          <Input
            id="newGuestCollectionName"
            placeholder={i18next.t("e.g., My Research Data")}
            value={bucketName}
            onChange={(e) => setBucketName(e.target.value)}
            fluid
            ariaDescribedby="guestCollectionNameHelptext"
          />
          <div id="guestCollectionNameHelptext" className="helptext mt-5 rel-mb-1">
            {i18next.t("This is the name other people will see for your data collection.")}
          </div>
        </div>
        <div
          className="field rel-mt-1 mb-0"
          role="radiogroup"
          aria-labelledby="guestCollectionVisibilityLabel"
          aria-describedby="guestCollectionVisibilityHelptext"
        >
          <label id="guestCollectionVisibilityLabel" className="invenio-field-label">
            {i18next.t("Guest collection visibility")}
          </label>
          <div className="inline fields mb-0">
            <div className="field mb-0">
              <Checkbox
                radio
                label={i18next.t("Public")}
                name="guestCollectionVisibility"
                value="public"
                checked={isPublic}
                onChange={() => setIsPublic(true)}
              />
            </div>
            <div className="field mb-0">
              <Checkbox
                radio
                label={i18next.t("Private")}
                name="guestCollectionVisibility"
                value="private"
                checked={!isPublic}
                onChange={() => setIsPublic(false)}
              />
            </div>
          </div>
          <div id="guestCollectionVisibilityHelptext" className="helptext mt-0 rel-mb-2">
            {isPublic
              ? i18next.t("Anyone with the link can access this collection.")
              : i18next.t("Only you and users you grant access to can view this.")}
          </div>
        </div>
        {gcCreationError && <Message negative>{gcCreationError}</Message>}
        <Button
          primary
          disabled={!bucketName || isCreatingGC}
          loading={isCreatingGC}
          onClick={handleCreateGuestCollection}
        >
          Create & Link Collection
        </Button>
      </Segment>
    </div>
  );
};

export { GuestCollectionCreator };
