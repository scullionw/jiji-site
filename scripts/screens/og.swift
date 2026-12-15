// Render a 1200 x 630 social card from the product icon and tour.
// Run in the site root with swift scripts/screens/og.swift <output.png>.
import AppKit

let canvas = NSRect(x: 0, y: 0, width: 1200, height: 630)
let bitmap = NSBitmapImageRep(
    bitmapDataPlanes: nil, pixelsWide: 1200, pixelsHigh: 630, bitsPerSample: 8,
    samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
    bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
NSGraphicsContext.current?.imageInterpolation = .high

func color(_ hex: Int) -> NSColor {
    NSColor(srgbRed: CGFloat(hex >> 16) / 255, green: CGFloat(hex >> 8 & 255) / 255,
            blue: CGFloat(hex & 255) / 255, alpha: 1)
}

@discardableResult
func text(_ string: String, _ x: CGFloat, _ top: CGFloat, _ size: CGFloat, _ weight: NSFont.Weight,
          _ hex: Int, tracking: CGFloat = 0) -> CGFloat {
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: size, weight: weight), .foregroundColor: color(hex),
        .kern: tracking,
    ]
    let label = NSAttributedString(string: string, attributes: attrs)
    label.draw(at: NSPoint(x: x, y: canvas.height - top - label.size().height))
    return x + label.size().width
}

color(0x171a23).setFill()
canvas.fill()
NSImage(contentsOfFile: "public/jiji-icon.png")!.draw(in: NSRect(x: 59, y: 523, width: 78, height: 78))
text("Jiji", 146, 36, 51, .semibold, 0xeff2fa, tracking: -1.5)
let next = text("A native workbench for ", 291, 27, 65, .medium, 0xeff2fa, tracking: -1.2)
text("Jujutsu", next, 27, 65, .semibold, 0x959dff, tracking: -1.2)
color(0x4c5365).setFill()
NSRect(x: 250, y: 538, width: 2, height: 48).fill()

let shot = NSImage(contentsOfFile: "public/screens/graph-dark.webp")!
let width: CGFloat = 1066
let height = width * shot.size.height / shot.size.width
let frame = NSRect(x: (canvas.width - width) / 2, y: canvas.height - height - 136, width: width, height: height)
let shape = NSBezierPath(roundedRect: frame, xRadius: 13, yRadius: 13)
NSGraphicsContext.saveGraphicsState()
shape.addClip()
shot.draw(in: frame)
NSGraphicsContext.restoreGraphicsState()
color(0x42485c).setStroke()
shape.stroke()
try bitmap.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
