"use client";

import React, { useRef } from "react";
import { motion, useMotionValue, useSpring, type HTMLMotionProps } from "framer-motion";

export const SPRING_PHYSICS = {
  type: "spring" as const,
  stiffness: 120,
  damping: 20,
};

export function BentoSurface({
  children,
  className = "",
  delay = 0,
  ...props
}: HTMLMotionProps<"div"> & { delay?: number }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ ...SPRING_PHYSICS, delay }}
      className={`rounded-3xl border border-slate-200/70 bg-white p-5 shadow-[0_16px_32px_-16px_rgba(0,0,0,0.06)] ${className}`}
      {...props}
    >
      {children}
    </motion.div>
  );
}

export const LivePulseDot = React.memo(function LivePulseDot({
  active = true,
}: {
  active?: boolean;
}) {
  return (
    <span className="relative flex h-2.5 w-2.5">
      {active && (
        <motion.span
          animate={{ scale: [1, 1.9, 1], opacity: [0.65, 0, 0.65] }}
          transition={{ duration: 2.2, repeat: Infinity, ease: "easeInOut" }}
          className="absolute inline-flex h-full w-full rounded-full bg-emerald-500"
        />
      )}
      <span
        className={`relative inline-flex h-2.5 w-2.5 rounded-full ${
          active ? "bg-emerald-600" : "bg-zinc-400"
        }`}
      />
    </span>
  );
});

export function MagneticButton({
  children,
  className = "",
  onClick,
}: {
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { stiffness: 180, damping: 18 });
  const springY = useSpring(y, { stiffness: 180, damping: 18 });

  function handleMouseMove(e: React.MouseEvent<HTMLDivElement>) {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    const offsetX = (e.clientX - (rect.left + rect.width / 2)) * 0.18;
    const offsetY = (e.clientY - (rect.top + rect.height / 2)) * 0.18;
    x.set(offsetX);
    y.set(offsetY);
  }

  function handleMouseLeave() {
    x.set(0);
    y.set(0);
  }

  return (
    <motion.div
      ref={ref}
      style={{ x: springX, y: springY }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      onClick={onClick}
      whileTap={{ scale: 0.98 }}
      className={`inline-block ${className}`}
    >
      {children}
    </motion.div>
  );
}

export function SkeletonBlock({ className = "" }: { className?: string }) {
  return (
    <div className={`relative overflow-hidden rounded-2xl bg-slate-100 ${className}`}>
      <motion.div
        animate={{ x: ["-100%", "100%"] }}
        transition={{ duration: 1.4, repeat: Infinity, ease: "easeInOut" }}
        className="absolute inset-0 bg-gradient-to-r from-transparent via-white/70 to-transparent"
      />
    </div>
  );
}
