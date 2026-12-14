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

func text(_ string: String, _ x: CGFloat, _ top: CGFloat, _ size: CGFloat, _ weight: NSFont.Weight,
          _ hex: Int, tracking: CGFloat = 0) {
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: size, weight: weight), .foregroundColor: color(hex),
        .kern: tracking,
    ]
    let label = NSAttributedString(string: string, attributes: attrs)
    label.draw(at: NSPoint(x: x, y: canvas.height - top - label.size().height))
}

color(0x171a23).setFill()
canvas.fill()
NSImage(contentsOfFile: "public/jiji-icon.png")!.draw(in: NSRect(x: 51, y: 516, width: 62, height: 62))
text("Jiji", 122, 63, 33, .semibold, 0xeff2fa, tracking: -1)
text("A desktop", 56, 159, 60, .semibold, 0xeff2fa, tracking: -1.9)
text("workbench for", 56, 222, 60, .semibold, 0xeff2fa, tracking: -1.9)
text("Jujutsu", 56, 285, 60, .semibold, 0x959dff, tracking: -1.9)
text("macOS on Apple Silicon", 58, 388, 24, .regular, 0xbbc2d4)
text("Linux and Windows alphas", 58, 423, 24, .regular, 0xbbc2d4)
text("jijiworkbench.com", 58, 538, 21, .medium, 0x9da6bb)

let shot = NSImage(contentsOfFile: "public/screens/graph-dark.webp")!
let width: CGFloat = 896
let height = width * shot.size.height / shot.size.width
let frame = NSRect(x: 499, y: (canvas.height - height) / 2, width: width, height: height)
let shape = NSBezierPath(roundedRect: frame, xRadius: 13, yRadius: 13)
NSGraphicsContext.saveGraphicsState()
shape.addClip()
shot.draw(in: frame)
NSGraphicsContext.restoreGraphicsState()
color(0x42485c).setStroke()
shape.stroke()
try bitmap.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
