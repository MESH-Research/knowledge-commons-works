// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Button, Icon, List, Popup } from "semantic-ui-react";
import { Trans } from "react-i18next";
import { i18next } from "@translations/invenio_app_rdm/i18next";
import apiClient from "@js/kcworks/utils/apiClient";
import { formatSizeGb, formatSizeBytes } from "@js/kcworks/utils/formatSize";
import { useCollapsibleHeight } from "@js/kcworks/utils/useCollapsibleHeight";

import {
  globusFileManagerUrl as buildGlobusFileManagerUrl,
  isGlobusAuthRequired,
  kcworksAuthStartURL,
} from "./common";

const EMPTY_ITEMS = [];

/**
 * Build an absolute path for a child entry under `parentPath`.
 *
 * @param {string} parentPath
 * @param {string} name
 * @returns {string}
 */
const childItemPath = (parentPath, name) =>
  parentPath === "/" ? `/${name}` : `${parentPath}/${name}`;

/**
 * Stable key for list membership / ordering.
 *
 * @param {{ name: string, type?: string }} item
 * @returns {string}
 */
const itemKey = (item) => `${item.type || "file"}:${item.name}`;

/**
 * Whether a Globus (or Globus-like) listing entry is a directory.
 *
 * @param {{ type?: string }} item
 * @returns {boolean}
 */
const isDirectoryEntry = (item) => {
  const type = (item?.type || "").toLowerCase();
  return type === "dir" || type === "folder";
};

/**
 * Semantic UI file-type icons keyed by lowercase extension.
 *
 * Names are Font Awesome 4 icons that Semantic UI ships. Unknown types fall
 * back to `file outline`.
 *
 * @type {Record<string, string>}
 */
const FILE_ICON_BY_EXT = {
  pdf: "file pdf outline",
  jpg: "file image outline",
  jpeg: "file image outline",
  png: "file image outline",
  gif: "file image outline",
  svg: "file image outline",
  webp: "file image outline",
  tif: "file image outline",
  tiff: "file image outline",
  bmp: "file image outline",
  ico: "file image outline",
  mp4: "file video outline",
  m4v: "file video outline",
  mov: "file video outline",
  avi: "file video outline",
  mkv: "file video outline",
  webm: "file video outline",
  wmv: "file video outline",
  mpg: "file video outline",
  mpeg: "file video outline",
  mp3: "file audio outline",
  wav: "file audio outline",
  flac: "file audio outline",
  ogg: "file audio outline",
  aac: "file audio outline",
  m4a: "file audio outline",
  wma: "file audio outline",
  zip: "file archive outline",
  tar: "file archive outline",
  gz: "file archive outline",
  tgz: "file archive outline",
  bz2: "file archive outline",
  xz: "file archive outline",
  "7z": "file archive outline",
  rar: "file archive outline",
  xls: "file excel outline",
  xlsx: "file excel outline",
  xlsm: "file excel outline",
  ods: "file excel outline",
  csv: "file excel outline",
  tsv: "file excel outline",
  doc: "file word outline",
  docx: "file word outline",
  odt: "file word outline",
  rtf: "file word outline",
  ppt: "file powerpoint outline",
  pptx: "file powerpoint outline",
  odp: "file powerpoint outline",
  js: "file code outline",
  jsx: "file code outline",
  ts: "file code outline",
  tsx: "file code outline",
  py: "file code outline",
  r: "file code outline",
  rb: "file code outline",
  java: "file code outline",
  c: "file code outline",
  cc: "file code outline",
  cpp: "file code outline",
  h: "file code outline",
  cs: "file code outline",
  go: "file code outline",
  rs: "file code outline",
  php: "file code outline",
  sh: "file code outline",
  json: "file code outline",
  xml: "file code outline",
  html: "file code outline",
  htm: "file code outline",
  css: "file code outline",
  scss: "file code outline",
  less: "file code outline",
  yml: "file code outline",
  yaml: "file code outline",
  toml: "file code outline",
  sql: "file code outline",
  ipynb: "file code outline",
  txt: "file text",
  md: "file text",
  rst: "file text",
  log: "file text",
  tex: "file text",
};

/**
 * Lowercase extension, including compound archive suffixes such as `tar.gz`.
 *
 * @param {string} name
 * @returns {string}
 */
const fileExtension = (name) => {
  const lower = String(name || "").toLowerCase();
  const compound = lower.match(/\.(tar\.(?:gz|bz2|xz)|tgz|tbz2)$/);
  if (compound) {
    return compound[1];
  }
  const dot = lower.lastIndexOf(".");
  if (dot <= 0 || dot === lower.length - 1) {
    return "";
  }
  return lower.slice(dot + 1);
};

/**
 * Semantic UI icon name for a listing file, based on its extension.
 *
 * @param {string} name
 * @returns {string}
 */
const fileIconName = (name) => FILE_ICON_BY_EXT[fileExtension(name)] || "file outline";

/**
 * Normalize an `ls` payload to an array of entries.
 *
 * @param {unknown} data
 * @returns {object[]}
 */
const asListingArray = (data) => {
  if (Array.isArray(data)) {
    return data;
  }
  if (data && Array.isArray(data.DATA)) {
    return data.DATA;
  }
  return [];
};

/**
 * List a folder via Globus. Used for access probes and child prefetch.
 *
 * Auth failures here must not flip the deposit Globus login gate: parallel
 * folder probes can return intermittent 401s while the root listing (and
 * sibling probes) still succeed. Root listing auth is handled in
 * `useGlobusRootFiles`.
 *
 * @param {string} endpointId
 * @param {string} path
 * @returns {Promise<{ ok: boolean, children: object[]|null }>}
 */
const fetchFolderListing = async (endpointId, path) => {
  try {
    const response = await apiClient.get(`/api/globus/ls/${endpointId}`, {
      params: { path },
    });
    return { ok: true, children: asListingArray(response.data) };
  } catch (err) {
    const status = err.response?.status;
    if (status !== 401 && status !== 403 && !isGlobusAuthRequired(err)) {
      console.error("Failed to list folder:", err);
    }
    return { ok: false, children: null };
  }
};

/**
 * Single-pass visibility classification for a directory listing.
 *
 * - When `probeDirectories` is false: trust the listing as returned (detail page).
 * - Files: always visible (no probe).
 * - Directories with `is_eligible` set: visible only when true (no probe).
 * - Directories without `is_eligible`: Globus `ls` probe when `probeDirectories`
 *   is true.
 *
 * @param {object[]} list
 * @param {boolean} [probeDirectories=true]
 * @returns {{ visible: object[], toProbe: object[], order: Map<string, number> }}
 */
const classifyItems = (list, probeDirectories = true) => {
  const visible = [];
  const toProbe = [];
  const order = new Map();

  if (!probeDirectories) {
    list.forEach((item, index) => {
      order.set(itemKey(item), index);
      visible.push(item);
    });
    return { visible, toProbe, order };
  }

  list.forEach((item, index) => {
    order.set(itemKey(item), index);
    if (!isDirectoryEntry(item)) {
      visible.push(item);
      return;
    }
    if (Object.prototype.hasOwnProperty.call(item, "is_eligible")) {
      if (item.is_eligible) {
        visible.push(item);
      }
      return;
    }
    toProbe.push(item);
  });

  return { visible, toProbe, order };
};

/**
 * Insert `item` into `prev` preserving original listing order.
 *
 * @param {object[]} prev
 * @param {object} item
 * @param {Map<string, number>} order
 * @returns {object[]}
 */
const insertInOriginalOrder = (prev, item, order) => {
  const key = itemKey(item);
  if (prev.some((entry) => itemKey(entry) === key)) {
    return prev;
  }
  const itemIndex = order.get(key);
  const next = [...prev];
  const insertAt = next.findIndex((entry) => order.get(itemKey(entry)) > itemIndex);
  if (insertAt === -1) {
    next.push(item);
  } else {
    next.splice(insertAt, 0, item);
  }
  return next;
};

/**
 * Resolve which items may appear in the tree.
 *
 * Classifies once, seeds visible rows, then inserts probed folders as they succeed.
 *
 * @param {object[]|null|undefined} items
 * @param {string} endpointId
 * @param {string} [parentPath="/"]
 * @param {boolean} [probeDirectories=true]
 * @returns {{ accessibleItems: object[], isChecking: boolean }}
 */
const useAccessibleItems = (items, endpointId, parentPath = "/", probeDirectories = true) => {
  const [accessibleItems, setAccessibleItems] = useState([]);
  const [isChecking, setIsChecking] = useState(false);

  // Stabilize dependency when parents rebuild arrays each render.
  const itemsSignature = useMemo(
    () =>
      (items || [])
        .map(
          (item) =>
            `${itemKey(item)}:${
              Object.prototype.hasOwnProperty.call(item, "is_eligible")
                ? String(!!item.is_eligible)
                : ""
            }`
        )
        .join("|"),
    [items]
  );

  useEffect(() => {
    let cancelled = false;
    const { visible, toProbe, order } = classifyItems(items || [], probeDirectories);

    setAccessibleItems(visible);

    if (!endpointId || toProbe.length === 0) {
      setIsChecking(false);
      return () => {
        cancelled = true;
      };
    }

    setIsChecking(true);

    Promise.all(
      toProbe.map(async (item) => {
        const path = childItemPath(parentPath, item.name);
        const { ok, children } = await fetchFolderListing(endpointId, path);
        if (ok && !cancelled) {
          setAccessibleItems((prev) =>
            insertInOriginalOrder(prev, { ...item, prefetchedChildren: children }, order)
          );
        }
      })
    ).finally(() => {
      if (!cancelled) {
        setIsChecking(false);
      }
    });

    return () => {
      cancelled = true;
    };
    // itemsSignature captures items contents; `items` used inside intentionally.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [itemsSignature, endpointId, parentPath, probeDirectories]);

  return { accessibleItems, isChecking };
};

/* Handle an error response when clicking a link to view files in Globus File Manager.
 *
 * - 403 Forbidden: Present confirm modal and redirect to Globus File Manager if
 *      the user selects "continue".
 * - globus_auth_required: Flip deposit `hasToken` when `setHasToken` is passed; otherwise
 *      confirm and send the user to Globus reconnect (detail page).
 * - 401 Unauthorized from KCWorks: Present alert and do not redirect.
 * - All other errors: Present fallback alert and do not redirect.
 */
function handleGlobusLinkError(err, globusFileManagerUrl, setHasToken) {
  const code = err.response?.data?.code;
  const message = err.response?.data?.message;

  if (code === "globus_forbidden") {
    const confirmContinue403 = window.confirm(
      (message || "You do not have permission to view this folder's contents.") +
        " If you continue to the Globus File Manager, you will see an empty directory." +
        "\n\nDo you still want to continue?"
    );
    if (confirmContinue403) {
      window.open(globusFileManagerUrl, "_blank");
    }
  } else if (isGlobusAuthRequired(err)) {
    if (setHasToken) {
      setHasToken(false);
      return;
    }
    const confirm401 = window.confirm(
      (message || "Your Globus session has expired or Globus authorization is required.") +
        "\n\nWould you like to reconnect Globus?"
    );
    if (confirm401) {
      window.location.href = kcworksAuthStartURL(
        window.location.pathname + window.location.search,
        {},
        true
      );
    }
  } else if (err.response?.status === 401 && !code) {
    window.alert("Your KCWorks session has expired. Please sign in again.");
  } else {
    window.alert(
      message ||
        "Could not verify access to this folder in Globus. The File Manager was not opened."
    );
  }
}

const TreeItem = ({
  item,
  endpointId,
  path = "/",
  autoOpen = false,
  globusAppDomain,
  selectedFolder,
  onSelectFolder,
  allowFolderSelect = true,
  probeDirectories = true,
  canPrefetch = true,
  setHasToken,
  depth = 0,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [rawChildren, setRawChildren] = useState(() => item.prefetchedChildren ?? null);
  const [loading, setLoading] = useState(false);
  const childrenFetchRef = useRef(null);
  const subtreeRef = useRef(null);

  const isDirectory = isDirectoryEntry(item);
  const currentItemPath = childItemPath(path, item.name);
  // Directory Globus opens: this folder, or the parent for files.
  const currentDirectoryPath = isDirectory ? currentItemPath : path === "/" ? "/" : path;
  const globusFileManagerUrl = buildGlobusFileManagerUrl(
    endpointId,
    currentDirectoryPath === "/" ? "/" : `${currentDirectoryPath}/`,
    globusAppDomain
  );

  // Classify and prefetch direct children asynchronously after the visible tree
  // paints (canPrefetch) or immediately if the user opens the folder first.
  const childItems = (isOpen || canPrefetch) && rawChildren ? rawChildren : EMPTY_ITEMS;
  const { accessibleItems: accessibleChildren, isChecking: isCheckingChildren } =
    useAccessibleItems(childItems, endpointId, currentItemPath, probeDirectories);

  const childrenReady = !loading && rawChildren !== null;
  const showLoader = loading || rawChildren === null || isCheckingChildren;
  const showEmpty =
    childrenReady && !isCheckingChildren && accessibleChildren.length === 0;
  const subtreeContentKey = `${showLoader ? "L" : "R"}:${showEmpty ? "E" : accessibleChildren.length}`;

  const {
    shouldRender: shouldRenderSubtree,
    animationClassName: subtreeAnimationClass,
    animationStyle: subtreeAnimationStyle,
    toggle: toggleSubtree,
  } = useCollapsibleHeight(subtreeRef, {
    open: isOpen,
    onOpen: () => setIsOpen(true),
    onClose: () => setIsOpen(false),
    contentKey: subtreeContentKey,
  });

  // If children have not been pre-fetched (in access probe), fetch them from LS
  const ensureChildren = useCallback(async () => {
    if (rawChildren !== null) {
      return rawChildren;
    }
    // avoid concurrent duplicate requests
    if (childrenFetchRef.current) {
      return childrenFetchRef.current;
    }
    childrenFetchRef.current = (async () => {
      const { ok, children } = await fetchFolderListing(endpointId, currentItemPath);
      const listing = ok ? children || [] : [];
      if (ok) {
        console.log("Fetched folder contents:", listing);
      }
      setRawChildren(listing);
      return listing;
    })().finally(() => {
      // clear request Ref so any new request can run
      childrenFetchRef.current = null;
    });
    return childrenFetchRef.current;
  }, [rawChildren, endpointId, currentItemPath]);

  // Prefer children captured during the access probe when the row appears.
  useEffect(() => {
    if (item.prefetchedChildren && rawChildren === null) {
      setRawChildren(item.prefetchedChildren);
    }
  }, [item.prefetchedChildren, rawChildren]);

  // Prefetch children for visible folders after the root tree has painted.
  useEffect(() => {
    if (
      !canPrefetch ||
      !isDirectory ||
      !endpointId ||
      rawChildren !== null ||
      item.prefetchedChildren
    ) {
      return;
    }
    ensureChildren();
  }, [canPrefetch, isDirectory, endpointId, rawChildren, item.prefetchedChildren, ensureChildren]);

  useEffect(() => {
    if (!autoOpen || !isDirectory || isOpen) {
      return;
    }
    let cancelled = false;
    (async () => {
      setLoading(true);
      try {
        await ensureChildren();
        if (!cancelled) {
          setIsOpen(true);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [autoOpen, isDirectory, isOpen, ensureChildren]);

  const handleGlobusLinkClick = async (e) => {
    e.preventDefault();
    e.stopPropagation();

    try {
      await apiClient.get(`/api/globus/ls/${endpointId}`, {
        params: { path: currentDirectoryPath },
      });
      window.open(globusFileManagerUrl, "_blank");
    } catch (err) {
      handleGlobusLinkError(err, globusFileManagerUrl, setHasToken);
    }
  };

  const handleFolderToggle = async (event) => {
    event.stopPropagation();
    event.preventDefault();
    if (!isDirectory) return;

    const nextOpenState = !isOpen;
    toggleSubtree();

    if (nextOpenState && rawChildren === null) {
      setLoading(true);
      try {
        await ensureChildren();
      } finally {
        setLoading(false);
      }
    }
  };

  /** Placeholder for future file click actions; stops parent folder toggle. */
  const handleFileClick = (e) => {
    e.stopPropagation();
  };

  const handleSelectClick = (e) => {
    e.stopPropagation();
    e.preventDefault();
    // Visible directories are already access-gated.
    onSelectFolder(currentItemPath);
  };

  const sizeLabel = item.size_gb ? formatSizeGb(item.size_gb) : formatSizeBytes(item.size);
  const indentClass = `file-tree-indent-${Math.min(Math.max(depth, 0), 12)}`;
  const childIndentClass = `file-tree-indent-${Math.min(Math.max(depth + 1, 0), 12)}`;

  const globusLink = (
    <Popup
      content="Open in Globus"
      trigger={
        <a href={globusFileManagerUrl} onClick={handleGlobusLinkClick} className="right floated">
          <Icon name="external alternate" color="blue" />
        </a>
      }
    />
  );

  // Reserve the Select / Selected column so file Globus links line up with folders.
  const folderSelectSlot = allowFolderSelect ? (
    <List.Content
      floated="right"
      className="file-tree-select-slot"
      aria-hidden={!isDirectory}
    >
      <Button
        size="mini"
        compact
        className="file-tree-select-sizer"
        tabIndex={-1}
        aria-hidden="true"
      >
        Selected
      </Button>
      {isDirectory && (
        <Button
          size="mini"
          compact
          color={selectedFolder === currentItemPath ? "blue" : null}
          onClick={handleSelectClick}
          className="file-tree-select"
        >
          {selectedFolder === currentItemPath ? "Selected" : "Select"}
        </Button>
      )}
    </List.Content>
  ) : null;

  if (!isDirectory) {
    return (
      <List.Item
        role="treeitem"
        aria-level={depth + 1}
        className={`middle aligned file-tree-row pt-5 pb-5 ${indentClass}`}
        onClick={handleFileClick}
      >
        {folderSelectSlot}
        <Icon name={fileIconName(item.name)} />
        <List.Content>
          {globusLink}
          <List.Header as="span" className="pl-5">
            {item.name}
          </List.Header>
        </List.Content>
      </List.Item>
    );
  }

  return (
    <List.Item
      role="treeitem"
      aria-expanded={isOpen}
      aria-level={depth + 1}
      className={`middle aligned file-tree-row folder-row mt-0 pt-5 pb-5 ${indentClass}`}
      onClick={handleFolderToggle}
    >
      {folderSelectSlot}
      <Icon name={isOpen ? "folder open" : "folder"} className="file-tree-folder-icon" />
      <List.Content>
        <List.Header as="span">
          {item.name}
          {globusLink}
          {sizeLabel && <List.Description className="muted ml-15">({sizeLabel})</List.Description>}
        </List.Header>
      </List.Content>

      {shouldRenderSubtree && (
        <div
          ref={subtreeRef}
          role="group"
          className={`list pt-0 file-tree-subtree${
            subtreeAnimationClass ? ` ${subtreeAnimationClass}` : ""
          }`}
          style={subtreeAnimationStyle}
        >
          {showLoader && (
            <List.Item
              role="treeitem"
              aria-level={depth + 2}
              className={`middle aligned file-tree-row pt-5 pb-5 ${childIndentClass}`}
            >
              {folderSelectSlot}
              <div
                className="ui mini active inline loader file-tree-subtree-loader"
                aria-label="Loading"
              />
            </List.Item>
          )}
          {showEmpty && (
            <List.Item className={`file-tree-row muted pt-5 pb-5 ${childIndentClass}`}>
              (Empty)
            </List.Item>
          )}
          {childrenReady &&
            accessibleChildren.map((child, idx) => (
              <TreeItem
                key={`${depth}-${itemKey(child)}-${idx}`}
                item={child}
                endpointId={endpointId}
                path={currentItemPath}
                depth={depth + 1}
                globusAppDomain={globusAppDomain}
                selectedFolder={selectedFolder}
                onSelectFolder={onSelectFolder}
                allowFolderSelect={allowFolderSelect}
                probeDirectories={probeDirectories}
                canPrefetch={canPrefetch}
                setHasToken={setHasToken}
              />
            ))}
        </div>
      )}
    </List.Item>
  );
};

const FileTree = ({
  initialFiles,
  endpointId,
  fieldPath,
  globusAppDomain,
  selectedFolder,
  onSelectFolder,
  searchQuery,
  containerTerm,
  allowFolderSelect = true,
  probeDirectories = true,
  setHasToken,
  depth = 0,
  className = undefined,
}) => {
  const filteredFiles = useMemo(() => {
    const files = asListingArray(initialFiles);
    if (!searchQuery) {
      return files;
    }
    return files.filter((f) => f.name.toLowerCase().includes(searchQuery.toLowerCase()));
  }, [initialFiles, searchQuery]);

  const { accessibleItems, isChecking } = useAccessibleItems(
    filteredFiles,
    endpointId,
    "/",
    probeDirectories
  );

  const [canPrefetch, setCanPrefetch] = useState(false);

  // Wait until root checks finish and the visible tree has painted before
  // starting background child prefetches so they don't compete with initial load.
  useEffect(() => {
    if (isChecking || accessibleItems.length === 0) {
      setCanPrefetch(false);
      return undefined;
    }
    const frameId = window.requestAnimationFrame(() => {
      setCanPrefetch(true);
    });
    return () => {
      window.cancelAnimationFrame(frameId);
    };
  }, [isChecking, accessibleItems.length, endpointId]);

  // Keep API compat for callers that pass fieldPath.
  void fieldPath;

  const effectiveContainerTerm = depth === 0 ? containerTerm : i18next.t("folder");

  return (
    <div className={`field ${className}`}>
      {isChecking && <div className="ui active centered inline loader mt-20 mb-10" />}

      {accessibleItems.length > 0 && (
        <List relaxed verticalAlign="middle" role="tree" className="file-tree">
          {accessibleItems.map((item, index) => (
            <TreeItem
              key={`suggested-${itemKey(item)}-${index}`}
              item={item}
              endpointId={endpointId}
              globusAppDomain={globusAppDomain}
              selectedFolder={selectedFolder}
              onSelectFolder={onSelectFolder}
              allowFolderSelect={allowFolderSelect}
              probeDirectories={probeDirectories}
              canPrefetch={canPrefetch}
              setHasToken={setHasToken}
              depth={depth}
            />
          ))}
        </List>
      )}

      {!isChecking && !searchQuery && filteredFiles.length === 0 && (
        <div className="ui message info">
          <Trans defaults="This collection is empty." />
        </div>
      )}

      {!isChecking && !!searchQuery && filteredFiles.length === 0 && (
        <div className="ui message info">
          <Trans
            defaults="No {{container}} found matching your search."
            values={{ container: effectiveContainerTerm }}
          />
        </div>
      )}

      {!isChecking && filteredFiles.length > 0 && accessibleItems.length === 0 && (
        <div className="ui message info">
          <Trans
            defaults="No {{container}} for which you have permissions."
            values={{ container: containerTerm || i18next.t("folder") }}
          />
        </div>
      )}
    </div>
  );
};

export { FileTree };
