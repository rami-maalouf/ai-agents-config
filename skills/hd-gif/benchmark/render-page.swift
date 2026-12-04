import AppKit

let width = 1920
let height = 4320
let sidebarWidth = 360
let words = "the quick render pipeline schedules layout before paint while native views commit their frames and the bridge flushes pending updates to keep scrolling smooth across every device"
  .split(separator: " ").map(String.init)
let accentColors: [NSColor] = [.systemBlue, .systemPink, .systemGreen, .systemOrange, .systemPurple, .systemTeal]

var randomState: UInt64 = 42
func nextRandom() -> Int {
  randomState = randomState &* 6364136223846793005 &+ 1442695040888963407
  return Int(randomState >> 33)
}

func sentence(_ wordCount: Int) -> String {
  (0..<wordCount).map { _ in words[nextRandom() % words.count] }.joined(separator: " ")
}

func draw(_ text: String, at point: NSPoint, font: NSFont, color: NSColor) {
  (text as NSString).draw(at: point, withAttributes: [.font: font, .foregroundColor: color])
}

let image = NSImage(size: NSSize(width: width, height: height))
image.lockFocusFlipped(true)

NSColor(white: 0.97, alpha: 1).setFill()
NSRect(x: 0, y: 0, width: width, height: height).fill()
NSColor(calibratedRed: 0.13, green: 0.14, blue: 0.18, alpha: 1).setFill()
NSRect(x: 0, y: 0, width: sidebarWidth, height: height).fill()

let sidebarFont = NSFont.systemFont(ofSize: 22, weight: .medium)
for row in 0..<60 {
  let color = NSColor(white: row % 7 == 0 ? 1 : 0.7, alpha: 1)
  draw(sentence(2).capitalized, at: NSPoint(x: 40, y: 40 + row * 70), font: sidebarFont, color: color)
}

let titleFont = NSFont.systemFont(ofSize: 34, weight: .semibold)
let bodyFont = NSFont.systemFont(ofSize: 24)
var cardTop = 40
while cardTop < height - 400 {
  NSColor.white.setFill()
  NSBezierPath(roundedRect: NSRect(x: 420, y: cardTop, width: 1440, height: 380), xRadius: 18, yRadius: 18).fill()
  let accent = accentColors[nextRandom() % accentColors.count]
  accent.setFill()
  NSBezierPath(ovalIn: NSRect(x: 460, y: cardTop + 40, width: 72, height: 72)).fill()
  draw(sentence(5).capitalized, at: NSPoint(x: 560, y: cardTop + 48), font: titleFont, color: .black)
  for line in 0..<5 {
    draw(sentence(14), at: NSPoint(x: 460, y: cardTop + 140 + line * 36), font: bodyFont, color: NSColor(white: 0.25, alpha: 1))
  }
  accent.setFill()
  NSBezierPath(roundedRect: NSRect(x: 1640, y: cardTop + 300, width: 180, height: 56), xRadius: 28, yRadius: 28).fill()
  cardTop += 420
}

image.unlockFocus()
let bitmap = NSBitmapImageRep(data: image.tiffRepresentation!)!
try bitmap.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
