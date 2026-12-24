import React, { useState } from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import apiClient from "@js/kcworks/utils/apiClient";
import { FolderCreator } from "./FolderCreator";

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

jest.mock("@js/kcworks/utils/apiClient", () => ({
  __esModule: true,
  default: {
    post: jest.fn(),
  },
}));

const PREFIX_HELPTEXT = "Your netID will be prefixed onto the {{container}} name you provide here.";

const FolderCreatorWithState = ({ subfolderCreation, initialBucketName = "" }) => {
  const [bucketName, setBucketName] = useState(initialBucketName);
  return (
    <FolderCreator
      containerTerm="Bucket"
      bucketName={bucketName}
      setBucketName={setBucketName}
      selectedMappedCollection="mapped-1"
      fetchRootFiles={jest.fn().mockResolvedValue(undefined)}
      setHasToken={jest.fn()}
      setSelectedFolder={jest.fn()}
      setActiveTab={jest.fn()}
      updateGlobusState={jest.fn()}
      subfolderCreation={subfolderCreation}
    />
  );
};

describe("FolderCreator required_prefix", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    apiClient.post.mockResolvedValue({
      data: {
        bucket_id: "jdoe-my-dataset",
        guest_collection_id: "gc-1",
        path: "/jdoe-my-dataset",
      },
    });
  });

  it("displays a fixed prefix label, helptext, and aria-describedby when configured", async () => {
    const { container } = render(
      <FolderCreatorWithState
        subfolderCreation={{
          enabled: true,
          max_gb: 50,
          required_prefix: "jdoe-",
          prefix_helptext: PREFIX_HELPTEXT,
        }}
      />
    );

    const prefixLabel = container.querySelector(".ui.labeled.input .ui.label");
    expect(prefixLabel).toBeInTheDocument();
    expect(prefixLabel).toHaveTextContent("jdoe-");

    const nameInput = screen.getByLabelText("New bucket name");
    const helptext = screen.getByText(
      "Your netID will be prefixed onto the bucket name you provide here."
    );
    expect(nameInput).toHaveAttribute("aria-describedby", helptext.id);

    const sizeInput = screen.getByLabelText("Desired bucket size (in GB)");
    expect(sizeInput).toHaveAttribute("aria-describedby", "bucketSizeGbHelptext");
    expect(container.querySelector("#bucketSizeGbHelptext")).toHaveTextContent("Maximum 50 GB.");

    fireEvent.change(nameInput, { target: { value: "my-dataset" } });
    fireEvent.click(screen.getByRole("button", { name: "Create new bucket" }));

    await waitFor(() => {
      expect(apiClient.post).toHaveBeenCalledWith("/api/globus/provision", {
        bucket_name: "jdoe-my-dataset",
        mapped_collection_id: "mapped-1",
        size_gb: 50,
      });
    });
  });

  it("omits the prefix label, helptext, and name-input aria-describedby when not configured", async () => {
    const { container } = render(
      <FolderCreatorWithState
        subfolderCreation={{
          enabled: true,
          max_gb: 50,
          prefix_helptext: PREFIX_HELPTEXT,
        }}
      />
    );

    expect(container.querySelector(".ui.labeled.input")).not.toBeInTheDocument();
    expect(screen.queryByText(/netID will be prefixed/)).not.toBeInTheDocument();

    const nameInput = screen.getByLabelText("New bucket name");
    expect(nameInput).not.toHaveAttribute("aria-describedby");

    fireEvent.change(nameInput, { target: { value: "my-dataset" } });
    fireEvent.click(screen.getByRole("button", { name: "Create new bucket" }));

    await waitFor(() => {
      expect(apiClient.post).toHaveBeenCalledWith("/api/globus/provision", {
        bucket_name: "my-dataset",
        mapped_collection_id: "mapped-1",
        size_gb: 50,
      });
    });
  });
});
