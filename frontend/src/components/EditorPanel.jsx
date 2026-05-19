import React, { useRef, useEffect } from 'react';
import Editor from '@monaco-editor/react';

const EditorPanel = ({ code, setCode, currentLine, isRunning }) => {
  const editorRef = useRef(null);
  const monacoRef = useRef(null);
  const decorationsRef = useRef([]);

  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;
    monacoRef.current = monaco;
  };

  useEffect(() => {
    if (editorRef.current && monacoRef.current) {
      if (currentLine) {
        decorationsRef.current = editorRef.current.deltaDecorations(
          decorationsRef.current,
          [{
            range: new monacoRef.current.Range(currentLine, 1, currentLine, 1),
            options: { isWholeLine: true, className: 'highlight-line' }
          }]
        );
      } else {
        decorationsRef.current = editorRef.current.deltaDecorations(decorationsRef.current, []);
      }
    }
  }, [currentLine]);

  return (
    <Editor
      height="100%"
      defaultLanguage="cpp"
      theme="vs-dark"
      value={code}
      onChange={(value) => setCode(value)}
      onMount={handleEditorDidMount}
      options={{ minimap: { enabled: false }, fontSize: 14, readOnly: isRunning }}
    />
  );
};

export default EditorPanel;
