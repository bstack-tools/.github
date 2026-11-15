// Prints per-glyph advance widths (at 1pt) for the fonts the artwork uses, as JSON.
import AppKit
let fonts = ["500": "AvenirNext-Medium", "600": "AvenirNext-DemiBold", "700": "AvenirNext-Bold",
             "800": "AvenirNext-Heavy", "round": "ArialRoundedMTBold"]
var chars = (32...126).map { String(UnicodeScalar(UInt8($0))) }
chars += ["’", "·", "→"]
var out: [String: [String: Double]] = [:]
for (key, name) in fonts {
    guard let f = NSFont(name: name, size: 100) else { fatalError(name) }
    var table: [String: Double] = [:]
    for c in chars { table[c] = Double((c as NSString).size(withAttributes: [.font: f]).width) / 100 }
    out[key] = table
}
let data = try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
