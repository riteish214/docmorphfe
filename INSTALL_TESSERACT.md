# Installing Tesseract OCR for DocMorph

## Windows Installation

### Method 1: Direct Download (Recommended)
1. Go to: https://github.com/UB-Mannheim/tesseract/wiki
2. Download the latest Windows installer (e.g., `tesseract-ocr-w64-setup-5.3.3.20231005.exe`)
3. Run the installer as Administrator
4. **Important**: During installation, make sure to check "Add to PATH" option
5. Restart your command prompt/terminal after installation

### Method 2: Using Chocolatey
```bash
choco install tesseract
```

### Method 3: Using Scoop
```bash
scoop install tesseract
```

## Verify Installation
After installation, open a new command prompt and run:
```bash
tesseract --version
```

You should see output like:
```
tesseract 5.3.3
 leptonica-1.83.1
  libgif 5.2.1 : libjpeg 8d (libjpeg-turbo 3.0.0) : libpng 1.6.40 : libtiff 4.6.0 : zlib 1.2.13 : libwebp 1.3.2 : libopenjp2 2.4.0
```

## Alternative: Manual Path Configuration
If Tesseract is installed but not in PATH, you can configure the path in the OCR processor:

1. Find your Tesseract installation directory (usually `C:\Program Files\Tesseract-OCR\`)
2. Edit `utils/ocr_processor.py`
3. Uncomment and update this line:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Testing OCR Functionality
After installation, restart your Flask application and test the OCR feature with a scanned PDF.

## Troubleshooting
- **"tesseract is not installed or it's not in your PATH"**: Make sure Tesseract is installed and added to PATH
- **Permission errors**: Run your application as Administrator or check file permissions
- **Language support**: For non-English text, you may need to install additional language packs during Tesseract installation
