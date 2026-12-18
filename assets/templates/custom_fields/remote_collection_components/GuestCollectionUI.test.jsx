import React, { useState } from "react";
import { act, fireEvent, render, screen } from "@testing-library/react";

import { GuestCollectionUI } from "./GuestCollectionUI";

jest.mock("@translations/invenio_app_rdm/i18next", () => ({
  i18next: {
    t: (key, opts) => {
      if (!opts) {
        return key;
      }
      return key.replace(/\{\{(\w+)\}\}/g, (_, name) => opts[name] ?? "");
    },
  },
}));

jest.mock("./SelectedGuestCollection", () => ({
  SelectedGuestCollection: () => <div>selected-guest</div>,
}));

jest.mock("./GuestCollectionSelector", () => ({
  GuestCollectionSelector: () => <div>guest-selector</div>,
}));

jest.mock("./ExistingFolderUI", () => ({
  ExistingFolderUI: () => <div>existing-folder-panel</div>,
}));

jest.mock("./FolderCreator", () => ({
  FolderCreator: () => <div>folder-creator-panel</div>,
}));

const Harness = ({ initialTab = "existingGuest" }) => {
  const [activeTab, setActiveTab] = useState(initialTab);
  return (
    <GuestCollectionUI
      activeTab={activeTab}
      bucketName=""
      checkingCollections={false}
      checkError={null}
      currentEndpoint={{ container_term: "Folder" }}
      editingStep="guest"
      fetchMatchedCollections={jest.fn()}
      fetchRootFiles={jest.fn()}
      fieldPath="custom_fields.kcr:remote_data_collection"
      globusAppDomain=""
      isPublic={false}
      loadingTree={false}
      matchedCollections={[]}
      rootFiles={[]}
      searchQuery=""
      selectedFolder={null}
      selectedGuestCollection=""
      selectedMappedCollection="mapped-1"
      setActiveTab={setActiveTab}
      setBucketName={jest.fn()}
      setEditingStep={jest.fn()}
      setHasToken={jest.fn()}
      setIsPublic={jest.fn()}
      setSearchQuery={jest.fn()}
      setSelectedFolder={jest.fn()}
      treeError={null}
      updateGlobusState={jest.fn()}
    />
  );
};

describe("GuestCollectionUI tab swap", () => {
  beforeEach(() => {
    jest.useFakeTimers();
    window.matchMedia.mockImplementation((query) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: jest.fn(),
      removeListener: jest.fn(),
      addEventListener: jest.fn(),
      removeEventListener: jest.fn(),
      dispatchEvent: jest.fn(),
    }));
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it("slides the link tabs out left and the create tabs in from the right", () => {
    const { container } = render(<Harness />);

    fireEvent.click(screen.getByText(/create a new guest collection/i));

    const swap = container.querySelector(".guest-collection-tab-swap");
    expect(swap).toHaveClass("is-swapping", "is-swap-forward");
    expect(screen.getByText(/link existing guest collection/i)).toBeInTheDocument();
    expect(screen.getByText(/share existing folder/i)).toBeInTheDocument();
    expect(container.querySelector('[data-tab-set="link"]')).toHaveClass(
      "guest-collection-tab-set-outgoing"
    );
    expect(container.querySelector('[data-tab-set="create"]')).toHaveClass(
      "guest-collection-tab-set-incoming"
    );

    act(() => {
      jest.advanceTimersByTime(200);
    });

    expect(swap).not.toHaveClass("is-swapping");
    expect(screen.queryByText(/link existing guest collection/i)).not.toBeInTheDocument();
    expect(screen.getByText(/share existing folder/i)).toBeInTheDocument();
  });

  it("reverses the slide when returning to the link tabs", () => {
    const { container } = render(<Harness initialTab="existingFolder" />);

    fireEvent.click(container.querySelector(".chevron.left.icon").closest(".item"));

    const swap = container.querySelector(".guest-collection-tab-swap");
    expect(swap).toHaveClass("is-swapping", "is-swap-back");
    expect(container.querySelector('[data-tab-set="create"]')).toHaveClass(
      "guest-collection-tab-set-outgoing"
    );
    expect(container.querySelector('[data-tab-set="link"]')).toHaveClass(
      "guest-collection-tab-set-incoming"
    );

    act(() => {
      jest.advanceTimersByTime(200);
    });

    expect(screen.queryByText(/share existing folder/i)).not.toBeInTheDocument();
    expect(screen.getByText(/link existing guest collection/i)).toBeInTheDocument();
  });

  it("does not swap tab sets when moving between create tabs", () => {
    const { container } = render(<Harness initialTab="existingFolder" />);

    fireEvent.click(screen.getByText(/create new folder/i));

    expect(container.querySelector(".guest-collection-tab-swap")).not.toHaveClass(
      "is-swapping"
    );
    expect(screen.getByText(/share existing folder/i)).toBeInTheDocument();
    expect(screen.getByText(/create new folder/i)).toBeInTheDocument();
    expect(screen.getByText("folder-creator-panel")).toBeInTheDocument();
  });

  it("skips the swap animation when the user prefers reduced motion", () => {
    window.matchMedia.mockImplementation((query) => ({
      matches: query === "(prefers-reduced-motion: reduce)",
      media: query,
      onchange: null,
      addListener: jest.fn(),
      removeListener: jest.fn(),
      addEventListener: jest.fn(),
      removeEventListener: jest.fn(),
      dispatchEvent: jest.fn(),
    }));

    const { container } = render(<Harness />);
    fireEvent.click(screen.getByText(/create a new guest collection/i));

    expect(container.querySelector(".guest-collection-tab-swap")).not.toHaveClass(
      "is-swapping"
    );
    expect(screen.queryByText(/link existing guest collection/i)).not.toBeInTheDocument();
    expect(screen.getByText(/share existing folder/i)).toBeInTheDocument();
  });
});
