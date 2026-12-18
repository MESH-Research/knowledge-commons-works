import React, { useRef, useState } from "react";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { useCollapsibleHeight } from "./useCollapsibleHeight";

const mockReducedMotion = (reduced) => {
  window.matchMedia = jest.fn().mockImplementation((query) => ({
    matches: reduced && query === "(prefers-reduced-motion: reduce)",
    media: query,
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    addListener: jest.fn(),
    removeListener: jest.fn(),
    dispatchEvent: jest.fn(),
  }));
};

const TestCollapsible = ({
  initialOpen = false,
  durationMs = 120,
  initialContentKey = "initial",
  scrollHeightValue = 80,
  rectHeightValue = 80,
}) => {
  const [open, setOpen] = useState(initialOpen);
  const [contentKey, setContentKey] = useState(initialContentKey);
  const [heightPx, setHeightPx] = useState(scrollHeightValue);
  const panelRef = useRef(null);

  const {
    shouldRender,
    animationClassName,
    animationStyle,
    toggle,
  } = useCollapsibleHeight(panelRef, {
    open,
    onOpen: () => setOpen(true),
    onClose: () => setOpen(false),
    durationMs,
    contentKey,
  });

  const attachRef = (node) => {
    panelRef.current = node;
    if (node) {
      Object.defineProperty(node, "scrollHeight", {
        configurable: true,
        get: () => heightPx,
      });
      node.getBoundingClientRect = () => ({
        height: rectHeightValue,
        width: 200,
        top: 0,
        left: 0,
        right: 200,
        bottom: rectHeightValue,
      });
    }
  };

  return (
    <div>
      <button type="button" onClick={toggle}>
        Toggle
      </button>
      <button
        type="button"
        onClick={() => {
          setHeightPx(160);
          setContentKey("loaded");
        }}
      >
        Grow
      </button>
      {shouldRender && (
        <div
          ref={attachRef}
          data-testid="panel"
          className={animationClassName}
          style={animationStyle}
        >
          Panel body
        </div>
      )}
    </div>
  );
};

describe("useCollapsibleHeight", () => {
  beforeEach(() => {
    jest.useFakeTimers();
    mockReducedMotion(false);
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  test("stays unmounted while closed, then animates open and clears classes on finish", () => {
    render(<TestCollapsible />);
    expect(screen.queryByTestId("panel")).not.toBeInTheDocument();

    fireEvent.click(screen.getByText("Toggle"));

    const panel = screen.getByTestId("panel");
    expect(panel).toHaveClass("collapsible-height-animating");
    expect(panel).toHaveClass("collapsible-height-opening");
    expect(panel.style.height).toBe("80px");
    expect(panel.style.getPropertyValue("--collapsible-height-duration")).toBe("120ms");

    act(() => {
      jest.advanceTimersByTime(200);
    });

    expect(panel).not.toHaveClass("collapsible-height-animating");
    expect(panel).not.toHaveClass("collapsible-height-opening");
    expect(panel.style.height).toBe("");
  });

  test("keeps panel mounted while animating closed, then unmounts on finish", () => {
    render(<TestCollapsible initialOpen />);
    const panel = screen.getByTestId("panel");

    fireEvent.click(screen.getByText("Toggle"));

    expect(screen.getByTestId("panel")).toBeInTheDocument();
    expect(panel).toHaveClass("collapsible-height-animating");
    expect(panel).toHaveClass("collapsible-height-closing");
    expect(panel.style.height).toBe("0px");

    act(() => {
      jest.advanceTimersByTime(200);
    });

    expect(screen.queryByTestId("panel")).not.toBeInTheDocument();
  });

  test("resizes smoothly without re-fading when contentKey changes while open", () => {
    render(<TestCollapsible />);

    fireEvent.click(screen.getByText("Toggle"));
    act(() => {
      jest.advanceTimersByTime(200);
    });

    const panel = screen.getByTestId("panel");
    fireEvent.click(screen.getByText("Grow"));

    expect(panel).toHaveClass("collapsible-height-animating");
    expect(panel).not.toHaveClass("collapsible-height-opening");
    expect(panel).not.toHaveClass("collapsible-height-closing");
    expect(panel.style.height).toBe("160px");

    act(() => {
      jest.advanceTimersByTime(200);
    });

    expect(panel).not.toHaveClass("collapsible-height-animating");
    expect(panel.style.height).toBe("");
  });

  test("opens and closes immediately when prefers-reduced-motion is enabled", () => {
    mockReducedMotion(true);
    render(<TestCollapsible />);

    fireEvent.click(screen.getByText("Toggle"));
    const panel = screen.getByTestId("panel");
    expect(panel).not.toHaveClass("collapsible-height-animating");
    expect(panel.style.height).toBe("");

    fireEvent.click(screen.getByText("Toggle"));
    expect(screen.queryByTestId("panel")).not.toBeInTheDocument();
  });
});
