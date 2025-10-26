// src/App.js
import React, { useState } from 'react';
import './App.css'; // We will create this file next

function App() {
  const [notes, setNotes] = useState(''); // Holds the text from the textarea
  const [result, setResult] = useState('');
  const [quiz, setQuiz] = useState(null); // Holds the API response
  const [loading, setLoading] = useState(false); // Shows a "loading..." message

  // We define the backend API's URL
  // This must match the port you're running FastAPI on
  const API_URL = 'http://localhost:8000';

  const handleGenerateQuiz = async () => {
    setLoading(true);
    setResult(''); // Clear previous results
    setQuiz(null);

    try {
      const response = await fetch(`${API_URL}/generate-quiz`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        // Send the notes text in the format the backend expects
        body: JSON.stringify({
          text: notes,
          num_questions: 5 
        }), 
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // The backend sends back a JSON *string*. We parse it.
      const data = await response.json();
      
      // We parse the *inner* JSON string to get the quiz array
      const quizArray = JSON.parse(data);

      // --- CHANGE IS HERE ---
      // Instead of setting the 'result' state with a string...
      // setResult(JSON.stringify(quizArray, null, 2));
      
      // ...we set the 'quiz' state with the array.
      setQuiz(quizArray); // <-- CHANGED

    } catch (error) {
      console.error('Error generating quiz:', error);
      setResult(`An error occurred: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateSummary = async () => {
    setLoading(true);
    setResult(''); // Clear previous results
    setQuiz(null); // <-- ADDED: Also clear the quiz results

    try {
      const response = await fetch(`${API_URL}/generate-summary`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: notes }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // This endpoint returns an object like {"summary": "..."}
      const data = await response.json();
      
      // We display the summary text directly
      setResult(data.summary);

    } catch (error) {
      console.error('Error generating summary:', error);
      setResult(`An error occurred: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Study Bot 🤖</h1>
        <p>Paste your notes below and get AI-powered study tools.</p>
        
        <textarea
          className="notes-input"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Paste your study notes here..."
        />

        <div className="button-group">
          <button onClick={handleGenerateSummary} disabled={loading || !notes}>
            {loading ? 'Thinking...' : 'Generate Summary'}
          </button>
          <button onClick={handleGenerateQuiz} disabled={loading || !notes}>
            {loading ? 'Thinking...' : 'Generate 5-Question Quiz'}
          </button>
        </div>

        {loading && <div className="loading-spinner"></div>}

        {result && (
          <div className="result-container">
            <h2>Your Results:</h2>
            {/* Using <pre> makes the JSON or bullet points format nicely */}
            <pre className="result-text">{result}</pre>
          </div>
        )}

        {/* --- ADD THIS ENTIRE NEW BLOCK --- */}
        {/* This block renders the quiz array as formatted HTML */}
        {quiz && (
          <div className="quiz-container">
            <h2>Your Quiz:</h2>
            
            {/* Loop over every question in the quiz array */}
            {quiz.map((q, index) => (
              
              // 'key' is required by React for lists
              <div key={index} className="question-block">
              
                {/* The question */}
                <h3>{index + 1}. {q.question}</h3>
                
                {/* The list of options */}
                <ul>
                  {q.options.map((opt, i) => (
                    <li key={i}>{opt}</li>
                  ))}
                </ul>
                
                {/* The correct answer */}
                <p><strong>Answer:</strong> {q.correct_answer}</p>
              </div>
            ))}
          </div>
        )}
        {/* --- END OF NEW BLOCK --- */}

      </header>
    </div>
  );
}

export default App;