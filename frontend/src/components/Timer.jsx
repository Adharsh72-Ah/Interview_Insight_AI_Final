import React, { useEffect, useState } from 'react';

const Timer = ({ totalSeconds, onTimeUp, isActive = true, showWarning = true }) => {
  const [timeLeft, setTimeLeft] = useState(totalSeconds);
  const [isWarning, setIsWarning] = useState(false);

  useEffect(() => {
    setTimeLeft(totalSeconds);
  }, [totalSeconds]);

  useEffect(() => {
    if (!isActive || timeLeft <= 0) return;

    const interval = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          onTimeUp?.();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [isActive, onTimeUp]);

  useEffect(() => {
    const isWarn = showWarning && timeLeft <= 10 && timeLeft > 0;
    setIsWarning(isWarn);
  }, [timeLeft, showWarning]);

  const minutes = Math.floor(timeLeft / 60);
  const seconds = timeLeft % 60;
  const formattedTime = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;

  return (
    <div className={`text-center py-4 px-6 rounded-lg font-mono text-2xl font-bold ${
      isWarning
        ? 'bg-red-500 text-white animate-pulse'
        : 'bg-gray-200 text-gray-800'
    }`}>
      ⏱️ {formattedTime}
    </div>
  );
};

export default Timer;
