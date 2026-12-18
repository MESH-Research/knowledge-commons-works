// Part of Knowledge Commons Works
// Copyright (C) 2023-2026, MESH Research
//
// Knowledge Commons Works is an instance of InvenioRDM, which is
// Copyright (c) 2019-2026, CERN
//
// Knowledge Commons Works and InvenioRDM are both free software;
// You can redistribute and/or modify them under the terms of the
// MIT License; see LICENSE file for more details.

import { useCallback, useLayoutEffect, useRef, useState } from "react";
import {
  DEFAULT_HEIGHT_TRANSITION_MS,
  prefersReducedMotion,
} from "@js/invenio_modular_deposit_form/util/animateElementHeight";
import { useMeasuredHeightAnimation } from "@js/invenio_modular_deposit_form/util/useMeasuredHeightAnimation";

const ANIMATING_CLASS = "collapsible-height-animating";
const OPENING_CLASS = "collapsible-height-opening";
const CLOSING_CLASS = "collapsible-height-closing";

/**
 * Measure an element's natural scrollHeight, ignoring any inline height lock.
 *
 * @param {HTMLElement} el
 * @returns {number}
 */
function measureNaturalHeight(el) {
  const prevHeight = el.style.height;
  el.style.height = "";
  const height = el.scrollHeight;
  el.style.height = prevHeight;
  return height;
}

/**
 * Measured-height expand/collapse hook for conditionally mounted containers
 * (such as tree subtrees or lazy panels) with concurrent opacity fade.
 *
 * Builds on `useMeasuredHeightAnimation` from `invenio-modular-deposit-form`:
 * - Keeps `shouldRender` true while `open || isAnimating` so closing panels
 *   can tween to `0px` and fade out before unmounting.
 * - Measures newly mounted panels in `useLayoutEffect` before paint so opening
 *   panels tween `0px → scrollHeight` and fade in with no visual flash.
 * - Smoothly resizes open panels when `contentKey` changes (e.g. loader → rows)
 *   without re-fading.
 * - Respects `prefers-reduced-motion: reduce`.
 *
 * Pair `animationClassName` and `animationStyle` with the global
 * `.collapsible-height-*` rules in `site.overrides`.
 *
 * @param {React.RefObject<HTMLElement | null>} elementRef
 * @param {object} options
 * @param {boolean} options.open Current logical open state.
 * @param {() => void} [options.onOpen] Called to transition `open` to `true`.
 * @param {() => void} [options.onClose] Called to transition `open` to `false`.
 * @param {number} [options.durationMs] Transition duration in milliseconds.
 * @param {unknown} [options.contentKey] Changing value while open triggers a
 *   height resize tween from the previous height to the new natural height.
 * @returns {{
 *   shouldRender: boolean,
 *   isAnimating: boolean,
 *   animationClassName: string,
 *   animationStyle: React.CSSProperties | undefined,
 *   expand: () => void,
 *   collapse: () => void,
 *   toggle: () => void,
 * }}
 */
export function useCollapsibleHeight(elementRef, options = {}) {
  const {
    open = false,
    durationMs = DEFAULT_HEIGHT_TRANSITION_MS,
    contentKey,
  } = options;

  const { isAnimating, scheduleHeightAnimation } = useMeasuredHeightAnimation(
    elementRef,
    { durationMs }
  );

  /** @type {["opening" | "closing" | "resizing" | null, React.Dispatch<React.SetStateAction<"opening" | "closing" | "resizing" | null>>]} */
  const [phase, setPhase] = useState(null);
  const wasOpenRef = useRef(open);
  const lastContentKeyRef = useRef(contentKey);
  const lastHeightRef = useRef(0);
  const optionsRef = useRef(options);
  optionsRef.current = options;

  useLayoutEffect(() => {
    const el = elementRef.current;
    const wasOpen = wasOpenRef.current;
    const contentChanged = lastContentKeyRef.current !== contentKey;
    wasOpenRef.current = open;
    lastContentKeyRef.current = contentKey;

    if (!open || !el) {
      if (!open) {
        lastHeightRef.current = 0;
      }
      return;
    }

    if (!wasOpen) {
      const toPx = measureNaturalHeight(el);
      lastHeightRef.current = toPx;
      if (!prefersReducedMotion() && toPx > 0) {
        setPhase("opening");
        scheduleHeightAnimation(0, toPx);
      }
      return;
    }

    if (contentChanged) {
      const fromPx = lastHeightRef.current;
      const toPx = measureNaturalHeight(el);
      lastHeightRef.current = toPx;
      if (!prefersReducedMotion() && Math.abs(toPx - fromPx) > 1) {
        setPhase("resizing");
        scheduleHeightAnimation(fromPx, toPx);
      }
    }
  }, [open, contentKey, elementRef, scheduleHeightAnimation]);

  const expand = useCallback(() => {
    const { open: isOpen, onOpen: handleOpen } = optionsRef.current;
    if (isOpen || isAnimating) {
      return;
    }
    if (handleOpen) {
      handleOpen();
    }
  }, [isAnimating]);

  const collapse = useCallback(() => {
    const { open: isOpen, onClose: handleClose } = optionsRef.current;
    if (!isOpen || isAnimating) {
      return;
    }
    const el = elementRef.current;
    if (!el || prefersReducedMotion()) {
      lastHeightRef.current = 0;
      if (handleClose) {
        handleClose();
      }
      return;
    }
    const fromPx = el.getBoundingClientRect().height;
    lastHeightRef.current = 0;
    if (fromPx > 0) {
      setPhase("closing");
      scheduleHeightAnimation(fromPx, 0);
    }
    if (handleClose) {
      handleClose();
    }
  }, [elementRef, isAnimating, scheduleHeightAnimation]);

  const toggle = useCallback(() => {
    if (optionsRef.current.open) {
      collapse();
    } else {
      expand();
    }
  }, [collapse, expand]);

  const shouldRender = open || isAnimating;
  const activePhase = isAnimating ? phase : null;

  let animationClassName = "";
  if (activePhase === "opening") {
    animationClassName = `${ANIMATING_CLASS} ${OPENING_CLASS}`;
  } else if (activePhase === "closing") {
    animationClassName = `${ANIMATING_CLASS} ${CLOSING_CLASS}`;
  } else if (activePhase === "resizing") {
    animationClassName = ANIMATING_CLASS;
  }

  const animationStyle = isAnimating
    ? { "--collapsible-height-duration": `${durationMs}ms` }
    : undefined;

  return {
    shouldRender,
    isAnimating,
    animationClassName,
    animationStyle,
    expand,
    collapse,
    toggle,
  };
}
