import React from "react";
import { fireEvent, render, screen } from "@testing-library/react";

import { EDITING_STEP } from "./common";
import { GuestCollectionSelector } from "./GuestCollectionSelector";

jest.mock("@translations/invenio_app_rdm/i18next", () => ({
  i18next: {
    t: (key) => key,
  },
}));

const matchedCollections = [
  { id: "guest-1", display_name: "First Guest" },
  { id: "guest-2", display_name: "Second Guest" },
];

describe("GuestCollectionSelector", () => {
  it("shows a Clear button only on the selected radio option and clears guest_collection_id", () => {
    const updateGlobusState = jest.fn();
    const setEditingStep = jest.fn();

    render(
      <GuestCollectionSelector
        checkingCollections={false}
        checkError={null}
        globusAppDomain=""
        matchedCollections={matchedCollections}
        selectedGuestCollection="guest-1"
        setEditingStep={setEditingStep}
        updateGlobusState={updateGlobusState}
      />
    );

    const clearButtons = screen.getAllByRole("button", { name: "Clear" });
    expect(clearButtons).toHaveLength(1);

    fireEvent.click(clearButtons[0]);

    expect(updateGlobusState).toHaveBeenCalledWith({ guest_collection_id: "" });
    expect(setEditingStep).not.toHaveBeenCalled();
  });

  it("does not show a Clear button when no guest collection is selected", () => {
    render(
      <GuestCollectionSelector
        checkingCollections={false}
        checkError={null}
        globusAppDomain=""
        matchedCollections={matchedCollections}
        selectedGuestCollection=""
        setEditingStep={jest.fn()}
        updateGlobusState={jest.fn()}
      />
    );

    expect(screen.queryByRole("button", { name: "Clear" })).not.toBeInTheDocument();
  });

  it("selects a guest collection and closes the editing step", () => {
    const updateGlobusState = jest.fn();
    const setEditingStep = jest.fn();

    render(
      <GuestCollectionSelector
        checkingCollections={false}
        checkError={null}
        globusAppDomain=""
        matchedCollections={matchedCollections}
        selectedGuestCollection=""
        setEditingStep={setEditingStep}
        updateGlobusState={updateGlobusState}
      />
    );

    fireEvent.click(screen.getByLabelText(/second guest/i));

    expect(updateGlobusState).toHaveBeenCalledWith({ guest_collection_id: "guest-2" });
    expect(setEditingStep).toHaveBeenCalledWith(EDITING_STEP.NONE);
  });
});
