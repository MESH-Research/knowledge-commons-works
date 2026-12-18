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
import { Trans } from "react-i18next";
import { Button, Grid, Icon, Menu, Message, Popup, Segment } from "semantic-ui-react";

import { i18next } from "@translations/invenio_app_rdm/i18next";

import { EDITING_STEP } from "./common";
import { SelectedGuestCollection } from "./SelectedGuestCollection";
import { FolderCreator } from "./FolderCreator";
import { ExistingFolderUI } from "./ExistingFolderUI";
import { GuestCollectionSelector } from "./GuestCollectionSelector";

const GUEST_COLLECTION_TABS = {
  NEW_FOLDER: "newFolder",
  EXISTING_FOLDER: "existingFolder",
  EXISTING_GUEST: "existingGuest",
};

const GUEST_TAB_SET = {
  LINK: "link",
  CREATE: "create",
};

/** Duration of the guest-collection tab-bar swap; keep in sync with menu.overrides. */
const GUEST_TAB_SWAP_MS = 200;

/** Basic Globus documentation linked from the guest collection help popup. */
const GLOBUS_DOCS_URL = "https://docs.globus.org/";

/**
 * Whether the link-existing tabs or the create/share tabs should be shown.
 *
 * @param {string} activeTab
 * @returns {string}
 */
const guestTabSetFor = (activeTab) =>
  activeTab === GUEST_COLLECTION_TABS.EXISTING_GUEST ? GUEST_TAB_SET.LINK : GUEST_TAB_SET.CREATE;

/**
 * Whether the user has requested reduced motion at the OS/browser level.
 *
 * @returns {boolean}
 */
const prefersReducedMotion = () =>
  typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Wrap a guest-collection tab in a hover tooltip. Tooltips are disabled on the
 * outgoing tab set so only the visible tabs show help.
 *
 * @param {string} content Tooltip text.
 * @param {object} options
 * @param {boolean} options.outgoing
 * @param {JSX.Element} item The `Menu.Item` to wrap.
 * @returns {JSX.Element}
 */
const withTabTooltip = (content, { outgoing }, item) => (
  <Popup content={content} disabled={outgoing} position="top center" trigger={item} />
);

/**
 * Build class names for one tab-set menu during a swap.
 *
 * @param {object} options
 * @param {boolean} options.outgoing
 * @param {boolean} options.swapping
 * @returns {string}
 */
const tabSetClassName = ({ outgoing, swapping }) => {
  const classes = ["mt-0", "mb-0", "guest-collection-tab-set"];
  if (outgoing) {
    classes.push("guest-collection-tab-set-outgoing");
  } else if (swapping) {
    classes.push("guest-collection-tab-set-incoming");
  }
  return classes.join(" ");
};

const GuestCollectionUI = ({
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
}) => {
  const containerTerm = i18next.t(currentEndpoint?.container_term || "Folder");
  const serverName =
    currentEndpoint?.non_functional_endpoint_display_name || i18next.t("this server");
  const tabSet = guestTabSetFor(activeTab);
  const [swapState, setSwapState] = useState({
    currentSet: tabSet,
    currentTab: activeTab,
    direction: "forward",
    outgoingSet: null,
    outgoingTab: null,
  });

  console.log("Active tab is", activeTab);

  // Adjust during render so the outgoing and incoming tab sets paint together.
  if (activeTab !== swapState.currentTab) {
    const nextSet = tabSet;
    const setChanged = nextSet !== swapState.currentSet;
    setSwapState({
      currentSet: nextSet,
      currentTab: activeTab,
      direction: nextSet === GUEST_TAB_SET.CREATE ? "forward" : "back",
      outgoingSet: setChanged && !prefersReducedMotion() ? swapState.currentSet : null,
      outgoingTab: setChanged ? swapState.currentTab : null,
    });
  }

  useEffect(() => {
    if (!swapState.outgoingSet) {
      return undefined;
    }
    const timer = window.setTimeout(() => {
      setSwapState((current) => ({
        ...current,
        outgoingSet: null,
        outgoingTab: null,
      }));
    }, GUEST_TAB_SWAP_MS);
    return () => window.clearTimeout(timer);
  }, [swapState.currentTab, swapState.outgoingSet]);

  const swapping = Boolean(swapState.outgoingSet);

  /**
   * @param {string} tabForActive
   * @param {object} options
   * @param {boolean} options.outgoing
   * @returns {JSX.Element}
   */
  const renderLinkTabs = (tabForActive, { outgoing }) => (
    <Menu
      pointing
      secondary
      className={tabSetClassName({ outgoing, swapping })}
      data-tab-set={GUEST_TAB_SET.LINK}
      aria-hidden={outgoing || undefined}
    >
      {withTabTooltip(
        i18next.t(
          "Link a Globus guest collection you've already created to share a {{container}} on {{server}}.",
          {
            container: containerTerm.toLowerCase(),
            server: serverName,
          }
        ),
        { outgoing },
        <Menu.Item
          name={i18next.t("Link existing guest collection")}
          active={tabForActive === GUEST_COLLECTION_TABS.EXISTING_GUEST}
          onClick={() => setActiveTab(GUEST_COLLECTION_TABS.EXISTING_GUEST)}
          tabIndex={outgoing ? "-1" : "0"}
          role="link"
        />
      )}
      {withTabTooltip(
        i18next.t(
          "Set up a new Globus guest collection to share files from an existing or new {{container}}.",
          { container: containerTerm.toLowerCase() }
        ),
        { outgoing },
        <Menu.Item
          name={i18next.t("Create a new guest collection")}
          active={tabForActive === GUEST_COLLECTION_TABS.EXISTING_FOLDER}
          onClick={() => setActiveTab(GUEST_COLLECTION_TABS.EXISTING_FOLDER)}
          tabIndex={outgoing ? "-1" : "0"}
          role="link"
        />
      )}
    </Menu>
  );

  /**
   * @param {string} tabForActive
   * @param {object} options
   * @param {boolean} options.outgoing
   * @returns {JSX.Element}
   */
  const renderCreateTabs = (tabForActive, { outgoing }) => (
    <Menu
      pointing
      secondary
      className={tabSetClassName({ outgoing, swapping })}
      data-tab-set={GUEST_TAB_SET.CREATE}
      aria-hidden={outgoing || undefined}
    >
      {withTabTooltip(
        i18next.t("Back to existing guest collections"),
        { outgoing },
        <Menu.Item
          active={tabForActive === GUEST_COLLECTION_TABS.EXISTING_GUEST}
          onClick={() => setActiveTab(GUEST_COLLECTION_TABS.EXISTING_GUEST)}
          tabIndex={outgoing ? "-1" : "0"}
          role="link"
        >
          <Icon name="chevron left" />
        </Menu.Item>
      )}
      {withTabTooltip(
        i18next.t(
          "Create a new guest collection for a {{container}} that already exists on {{server}}.",
          { container: containerTerm.toLowerCase(), server: serverName }
        ),
        { outgoing },
        <Menu.Item
          name={i18next.t("Share existing {{container}}", {
            container: containerTerm.toLowerCase(),
          })}
          active={tabForActive === GUEST_COLLECTION_TABS.EXISTING_FOLDER}
          onClick={() => setActiveTab(GUEST_COLLECTION_TABS.EXISTING_FOLDER)}
          tabIndex={outgoing ? "-1" : "0"}
          role="link"
        />
      )}
      {withTabTooltip(
        i18next.t("Create a new {{container}} on {{server}} and share it as a guest collection.", {
          container: containerTerm.toLowerCase(),
          server: serverName,
        }),
        { outgoing },
        <Menu.Item
          name={i18next.t("Create new {{container}}", {
            container: containerTerm.toLowerCase(),
          })}
          active={tabForActive === GUEST_COLLECTION_TABS.NEW_FOLDER}
          onClick={() => setActiveTab(GUEST_COLLECTION_TABS.NEW_FOLDER)}
          tabIndex={outgoing ? "-1" : "0"}
          role="link"
        />
      )}
    </Menu>
  );

  /**
   * @param {string} setName
   * @param {string} tabForActive
   * @param {object} options
   * @param {boolean} options.outgoing
   * @returns {JSX.Element}
   */
  const renderTabSet = (setName, tabForActive, { outgoing }) =>
    setName === GUEST_TAB_SET.LINK
      ? renderLinkTabs(tabForActive, { outgoing })
      : renderCreateTabs(tabForActive, { outgoing });

  const swapClassName = [
    "guest-collection-tab-swap",
    swapping ? "is-swapping" : "",
    swapping ? `is-swap-${swapState.direction}` : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <>
      {selectedGuestCollection && editingStep !== EDITING_STEP.GUEST ? (
        <SelectedGuestCollection
          {...{
            globusAppDomain,
            matchedCollections,
            selectedGuestCollection,
            setEditingStep,
            updateGlobusState,
          }}
        />
      ) : (
        <Grid.Row>
          <Grid.Column>
            <div className="description">
              {i18next.t(
                `To share files, you must have a {{container}} and must share its 
                 contents via a Globus "guest collection".`,
                { container: containerTerm.toLowerCase() }
              )}
              <Popup
                content={
                  <Trans
                    defaults="A {{container}} is the storage space on {{server}} that holds your files. A Globus guest collection is a shareable endpoint pointing to a {{container}} (or subfolder) that lets others view or download those files without giving them access to the rest of your storage. Learn more in the <docsLink>Globus documentation</docsLink>."
                    values={{ container: containerTerm.toLowerCase(), server: serverName }}
                    components={{
                      docsLink: (
                        <a href={GLOBUS_DOCS_URL} target="_blank" rel="noopener noreferrer" />
                      ),
                    }}
                  />
                }
                hoverable
                on={["hover", "click"]}
                position="top center"
                wide
                trigger={
                  <button
                    type="button"
                    className="guest-collection-help-trigger"
                    aria-label={i18next.t("More information about guest collections")}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      marginLeft: "0.35em",
                      cursor: "pointer",
                      color: "inherit",
                      verticalAlign: "baseline",
                    }}
                  >
                    <Icon name="question circle outline" aria-hidden="true" />
                  </button>
                }
              />
            </div>

            <Segment className="p-0">
              <div className={swapClassName}>
                {swapState.outgoingSet &&
                  renderTabSet(swapState.outgoingSet, swapState.outgoingTab, {
                    outgoing: true,
                  })}
                {renderTabSet(swapState.currentSet, activeTab, { outgoing: false })}
              </div>
              <Segment basic className="pb-0">
                {activeTab === GUEST_COLLECTION_TABS.EXISTING_GUEST && (
                  <GuestCollectionSelector
                    {...{
                      checkingCollections,
                      checkError,
                      globusAppDomain,
                      matchedCollections,
                      selectedGuestCollection,
                      setEditingStep,
                      showAll: true,
                      showHeading: false,
                      updateGlobusState,
                    }}
                  />
                )}

                {activeTab === GUEST_COLLECTION_TABS.EXISTING_FOLDER && (
                  <ExistingFolderUI
                    {...{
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
                    }}
                  />
                )}

                {/* FIXME: ensure underscores etc. are disallowed in bucket names */}
                {activeTab === GUEST_COLLECTION_TABS.NEW_FOLDER && (
                  <FolderCreator
                    {...{
                      containerTerm,
                      bucketName,
                      setBucketName,
                      selectedMappedCollection,
                      fetchRootFiles,
                      setHasToken,
                      setSelectedFolder,
                      setActiveTab,
                      updateGlobusState,
                      subfolderCreation: currentEndpoint?.subfolder_creation,
                    }}
                  />
                )}
              </Segment>
            </Segment>
            <div className="helptext">
              {i18next.t(
                `Files from your collection remain on your server. This KCWorks record 
                 provides information about and links to that content. It also makes your 
                 data discoverable in searches and on the record detail page.`,
                { container: containerTerm.toLowerCase() }
              )}
            </div>
          </Grid.Column>
        </Grid.Row>
      )}
    </>
  );
};

export { GuestCollectionUI, GUEST_COLLECTION_TABS };
