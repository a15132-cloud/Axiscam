"use client";

import Image from "next/image";
import { motion } from "framer-motion";

interface AxiscamLogoProps {
  /** Alto del isotipo en px; el ancho se deriva del aspect ratio real del archivo. */
  size?: number;
  className?: string;
  animateOnMount?: boolean;
}

const ASPECT_RATIO = 640 / 548;

export function AxiscamLogo({ size = 40, className, animateOnMount = true }: AxiscamLogoProps) {
  return (
    <motion.span
      className={`inline-flex shrink-0 ${className ?? ""}`}
      style={{ width: size * ASPECT_RATIO, height: size }}
      initial={animateOnMount ? { opacity: 0, y: 6 } : false}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
    >
      <Image
        src="/brand/axiscam-mark.png"
        alt="Axiscam"
        width={640}
        height={548}
        priority
        style={{ width: "100%", height: "100%", objectFit: "contain" }}
      />
    </motion.span>
  );
}
