"use client";

import { motion } from "framer-motion";

interface AxiscamLogoProps {
  size?: number;
  className?: string;
  /** Corre la animacion de "dibujado" de entrada. Desactivar para logos pequenos repetidos (ej. dentro de burbujas de chat). */
  animateOnMount?: boolean;
}

/**
 * El isotipo de Axiscam: una "A" formada por dos trazos diagonales gruesos
 * (uno azul, uno blanco) que no se tocan en la punta, con un pequeno trapecio
 * azul haciendo de travesano. Ver la imagen de referencia del proyecto.
 */
export function AxiscamLogo({ size = 96, className, animateOnMount = true }: AxiscamLogoProps) {
  return (
    <motion.svg
      viewBox="0 0 220 220"
      width={size}
      height={size}
      className={className}
      role="img"
      aria-label="Axiscam"
      whileHover={{ scale: 1.05 }}
      transition={{ type: "spring", stiffness: 220, damping: 18 }}
    >
      <defs>
        <linearGradient id="axiscam-blue" x1="0%" y1="100%" x2="70%" y2="0%">
          <motion.stop
            offset="0%"
            stopColor="#1447e6"
            animate={{ stopColor: ["#1447e6", "#2563eb", "#1447e6"] }}
            transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
          />
          <motion.stop
            offset="100%"
            stopColor="#5ea1ff"
            animate={{ stopColor: ["#5ea1ff", "#7cc4ff", "#5ea1ff"] }}
            transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
          />
        </linearGradient>
        <linearGradient id="axiscam-white" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor="#ffffff" />
          <stop offset="100%" stopColor="#c7d2e8" />
        </linearGradient>
        <filter id="axiscam-glow" x="-60%" y="-60%" width="220%" height="220%">
          <feGaussianBlur stdDeviation="9" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>

      <motion.circle
        cx="110"
        cy="110"
        r="95"
        fill="url(#axiscam-blue)"
        opacity={0.08}
        animate={{ opacity: [0.05, 0.14, 0.05], scale: [1, 1.05, 1] }}
        transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Pata izquierda, azul */}
      <motion.path
        d="M62 196 L128 24"
        stroke="url(#axiscam-blue)"
        strokeWidth={34}
        strokeLinecap="round"
        fill="none"
        filter="url(#axiscam-glow)"
        initial={animateOnMount ? { pathLength: 0, opacity: 0 } : undefined}
        animate={{ pathLength: 1, opacity: 1 }}
        transition={{ duration: 0.9, ease: "easeInOut" }}
      />

      {/* Pata derecha, blanca -- mas corta, deja el hueco arriba */}
      <motion.path
        d="M186 196 L133 58"
        stroke="url(#axiscam-white)"
        strokeWidth={34}
        strokeLinecap="round"
        fill="none"
        initial={animateOnMount ? { pathLength: 0, opacity: 0 } : undefined}
        animate={{ pathLength: 1, opacity: 1 }}
        transition={{ duration: 0.9, ease: "easeInOut", delay: 0.25 }}
      />

      {/* Travesano trapezoidal */}
      <motion.polygon
        points="95,150 145,150 158,178 82,178"
        fill="url(#axiscam-blue)"
        initial={animateOnMount ? { opacity: 0, scale: 0.6 } : undefined}
        animate={{ opacity: 1, scale: 1 }}
        style={{ transformOrigin: "120px 164px" }}
        transition={{ duration: 0.5, delay: 0.75, ease: "backOut" }}
      />
    </motion.svg>
  );
}
