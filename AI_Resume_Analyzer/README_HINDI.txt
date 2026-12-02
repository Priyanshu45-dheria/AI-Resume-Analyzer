AI RESUME ANALYZER - SETUP GUIDE

1. Python install karein aur VS Code mein project folder open karein.
2. MongoDB Community Server install karke MongoDB service start karein.
3. VS Code Terminal mein:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
4. App start karein:
   python app.py
5. Browser mein kholein:
   http://127.0.0.1:5000

PROJECT FILES:
- app.py: Flask application aur routes
- analyzer.py: PDF text extraction, skill detection, TF-IDF similarity
- database.py: MongoDB connection aur history save/read
- templates/: HTML pages
- static/style.css: frontend design
- uploads/: temporary uploaded PDF files (analysis ke baad delete)

MONGODB:
Database: AIResumeAnalyzer
Collection: analyses

IMPORTANT:
- Sirf text-selectable PDF supported hai. Scanned image PDF ke liye OCR feature abhi include nahi hai.
- Maximum PDF size 5 MB.
- ATS score educational estimate hai, official ATS score nahi.
- Skills list analyzer.py ke SKILLS variable mein edit ki ja sakti hai.
- MongoDB unavailable ho to analysis phir bhi chalega, lekin history save nahi hogi.
- Production use se pehle secret key, upload validation, privacy, authentication aur deployment security improve karein.


OCR SUPPORT (SCANNED PDF):
Ab project text-based aur scanned/image PDF dono read karne ki koshish karta hai.
Scanned PDF ke liye Tesseract OCR engine alag se install karna zaroori hai.

WINDOWS SETUP:
1. Tesseract OCR for Windows install karein.
2. Install ke baad aam taur par executable yahan hota hai:
   C:\Program Files\Tesseract-OCR\tesseract.exe
3. Agar Tesseract PATH mein add nahi hua, analyzer.py mein TESSERACT_CMD wali
   line ke neeche comment example ko uncomment karke apne install path se set karein.
4. Project terminal mein:
   pip install -r requirements.txt
   python app.py

OCR NOTES:
- Clear scanned PDFs par OCR behtar kaam karta hai.
- Blurry, tilted, handwritten ya low-resolution pages mein galti ho sakti hai.
- English resume ke liye default OCR language English hai.
- OCR extracted text ko manually verify karna chahiye.
