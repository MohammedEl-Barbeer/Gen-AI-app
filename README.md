# Smart University Assistant

A web-based information retrieval system for university regulations, course catalogs, and sample student records. It returns direct, source-backed results without guessing or generating unverified text, and includes an admin panel to manage files and usage limits.

## Demo

A short demo video covering both the Student Portal and the Admin Panel is attached to this repository.



https://github.com/user-attachments/assets/e1b409ad-71a6-430d-8215-1a6bf04d1e1a



## Main Features

- **Document-Based Retrieval (No Free Generation):** Shows a clear summary of the result first, followed by the exact matching excerpts with file name, page or row number, and match score.
- **No Guessing on Missing Data:** If a query does not match any indexed document, the system clearly reports that the information is not available.
- **Multi-Format Support:** Works with `PDF`, `DOCX`, `XLSX`, `CSV`, `MD`, and `TXT` files.
- **Student Record Lookup (CSV):** Computes the average, grade, and pass status for sample students from `data/students_sample.csv`.
- **Two Separate Interfaces:**
    - Student Portal (`index.php`) with a clean Arabic RTL layout.
    - Admin Panel (`admin.php`) for uploading or deleting files, rebuilding the index, managing usage limits, and viewing logs.
- **Reusable Across Faculties:** You can replace the indexed documents and change the site title in `.env` without modifying the core code.

## Requirements

- **XAMPP** (Apache + PHP 8+)
- **Python 3.10+** with a virtual environment (`venv`)
- Python packages: `pypdf`, `python-docx`, `openpyxl`

## Setup & Installation

1. **Place the project inside `htdocs`:**
   ```text
   C:\xampp\htdocs\athar-university-assistant
