// pdf_to_text.swift: print the text of every page of a PDF as JSON.
//
// Why Swift: macOS has a PDF reader built in (PDFKit), so nothing needs to be
// installed (CLAUDE.md 1.4.7: no new packages without Havid). It only works on a Mac.
// You do not run this file yourself: pilot/tools/pdftext.py compiles and calls it.
//
// Output: {"page_count": n, "pages": ["text of PDF page 1", "text of PDF page 2", ...]}

import Foundation
import PDFKit

let args = CommandLine.arguments
guard args.count >= 2 else {
    FileHandle.standardError.write("usage: pdf_to_text <file.pdf>\n".data(using: .utf8)!)
    exit(2)
}
guard let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("cannot open PDF: \(args[1])\n".data(using: .utf8)!)
    exit(1)
}
var pages: [String] = []
for i in 0..<doc.pageCount {
    pages.append(doc.page(at: i)?.string ?? "")
}
let out: [String: Any] = ["page_count": doc.pageCount, "pages": pages]
FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: out, options: []))
