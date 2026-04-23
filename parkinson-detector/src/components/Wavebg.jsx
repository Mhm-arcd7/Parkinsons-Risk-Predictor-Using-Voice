import { motion } from "framer-motion";

export default function Wavebg() {
  return (
    <div className="wave-container">
      {[0, 1, 2].map((i) => (
        <motion.svg
          key={i}
          viewBox="0 0 1440 320"
          className="wave"
          style={{ bottom: `${i * 40}px` }}
          animate={{ x: ["0%", "-50%"] }}
          transition={{
            duration: 12 + i * 4,
            repeat: Infinity,
            ease: "linear",
          }}
        >
          <path
            fill="url(#grad)"
            d="M0,160L80,170C160,180,320,200,480,190C640,180,800,140,960,130C1120,120,1280,140,1440,150L1440,320L0,320Z"
          />
          <defs>
            <linearGradient id="grad" x1="0" x2="1">
              <stop offset="0%" stopColor="#22d3ee" />
              <stop offset="100%" stopColor="#3b82f6" />
            </linearGradient>
          </defs>
        </motion.svg>
      ))}
    </div>
  );
}
