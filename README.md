# CodeCloneX-A-clone-detection-tool
Using this tool it is possible to detect clones amongst a bunch of codes that are submitted for the same problem.
# CodeCloneX

**CodeCloneX** is a Python-based tool for **code clone detection**, developed as part of the thesis *“Exploring Developer Patterns and Code Similarities: An In-Depth Study Using Code Stylometry, Developer Profiling, and Clone Detection in Software Projects.”*

---

## 🚀 Features
- **Tokenization & Normalization**  
  - Preserves keywords, normalizes identifiers → `$ID`, numbers → `$NUM`, strings → `$STR`.  
- **K-gram Hashing (k=20)**  
  - SHA-1 based k-gram fingerprints to detect recurring code fragments.  
- **Clone Detection**  
  - Reports clone pairs with a minimum length of 40 tokens.  
  - Supports **intra-file** and **inter-file** clone detection.  
- **Similarity Metrics**  
  - Percentage similarity between submissions.  
  - Lines of Code (LOC) coverage.  

---

## 📂 Project Structure

DevCloneProfiler/
│── src/ # Source code for clone detection
│── data/ # Sample input programs
│── results/ # Output clone reports
│── clone_detection.ipynb # Jupyter Notebook implementation
│── requirements.txt # Dependencies
│── README.md # Project documentation



📊 Example Results

Sample test case:

10–12 student solutions to the same problem were analyzed.

The tool successfully generated similarity percentages between submissions, e.g.:

File A	File B	Similarity (%)	LOC Coverage
user1.py	user3.py	78%	85 LOC
user2.py	user7.py	65%	60 LOC
















