import React from 'react';

const TerminalOutput = ({ stdout }) => {
  return (
    <div className="terminal-wrapper">
      <pre className="terminal">{stdout}</pre>
    </div>
  );
};

export default TerminalOutput;
