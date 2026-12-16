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

import { GuestCollectionCreator } from "./GuestCollectionCreator";
// import { GuestCollectionSelector } from "./GuestCollectionSelector";
import { FolderPicker } from "./FolderPicker";

const ExistingFolderUI = ({
  bucketName,
  checkingCollections,
  checkError,
  containerTerm,
  fetchMatchedCollections,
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
}) => {
  return (
    <div style={{ position: "relative" }}>
      <FolderPicker
        {...{
          containerTerm,
          fieldPath,
          globusAppDomain,
          loadingTree,
          rootFiles,
          searchQuery,
          selectedFolder,
          selectedMappedCollection,
          setHasToken,
          setSearchQuery,
          setSelectedFolder,
          treeError,
        }}
      />

      {selectedFolder && (
        <GuestCollectionCreator
          {...{
            bucketName,
            containerTerm,
            fetchMatchedCollections,
            isPublic,
            selectedFolder,
            selectedMappedCollection,
            setBucketName,
            setActiveTab,
            setEditingStep,
            setHasToken,
            setIsPublic,
            setSelectedFolder,
            updateGlobusState,
          }}
        />
      )}
    </div>
  );
};

export { ExistingFolderUI };
