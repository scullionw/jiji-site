// Turn a headless capture of the Jiji window into the two published images:
// the bare window (the site frames it in CSS) and the window with rounded
// corners and a shadow on a transparent ground (the README).
//
//   swift frame.swift <capture.png> <bare.png> <framed.png> <dark|light>
//
// A headless window has no title bar controls, so the three are drawn where
// the app places them: `traffic_light_position` (14, 14) in main.rs.
import AppKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let capture = args[1], bareOut = args[2], framedOut = args[3]
let dark = args[4] == "dark"

func load(_ path: String) -> CGImage {
    let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil)!
    return CGImageSourceCreateImageAtIndex(source, 0, nil)!
}

func save(_ image: CGImage, _ path: String) {
    let out = CGImageDestinationCreateWithURL(
        URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(out, image, nil)
    CGImageDestinationFinalize(out)
}

func canvas(_ width: Int, _ height: Int) -> CGContext {
    CGContext(
        data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
        space: CGColorSpace(name: CGColorSpace.sRGB)!,
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
}

func color(_ hex: UInt32, _ alpha: CGFloat = 1) -> CGColor {
    CGColor(
        srgbRed: CGFloat((hex >> 16) & 0xff) / 255, green: CGFloat((hex >> 8) & 0xff) / 255,
        blue: CGFloat(hex & 0xff) / 255, alpha: alpha)
}

let shot = load(capture)
let scale: CGFloat = 2  // captures are 2x
let w = shot.width, h = shot.height

// 1. The capture with the window controls drawn in.
let full = canvas(w, h)
full.draw(shot, in: CGRect(x: 0, y: 0, width: w, height: h))
let lights: [(UInt32, UInt32)] = [(0xFF5F57, 0xE0443E), (0xFEBC2E, 0xDEA123), (0x28C840, 0x1AAB29)]
for (index, (fill, edge)) in lights.enumerated() {
    let cx = (21 + CGFloat(index) * 20) * scale
    let cy = CGFloat(h) - 21 * scale  // CoreGraphics counts from the bottom
    let r = 6 * scale
    let circle = CGRect(x: cx - r, y: cy - r, width: 2 * r, height: 2 * r)
    full.setFillColor(color(fill))
    full.fillEllipse(in: circle)
    full.setStrokeColor(color(edge))
    full.setLineWidth(1)
    full.strokeEllipse(in: circle.insetBy(dx: 0.5, dy: 0.5))
}
let withLights = full.makeImage()!

// 2. The bare window at the published size.
let outW = 2280
let outH = Int((CGFloat(h) * CGFloat(outW) / CGFloat(w)).rounded())
let bare = canvas(outW, outH)
bare.interpolationQuality = .high
bare.draw(withLights, in: CGRect(x: 0, y: 0, width: outW, height: outH))
let bareImage = bare.makeImage()!
save(bareImage, bareOut)

// 3. The window on a transparent ground: rounded, edged, with its shadow.
// A README column is about 1000 points wide, so this one is smaller.
let winW = 1840
let winH = Int((CGFloat(h) * CGFloat(winW) / CGFloat(w)).rounded())
let small = canvas(winW, winH)
small.interpolationQuality = .high
small.draw(withLights, in: CGRect(x: 0, y: 0, width: winW, height: winH))
let smallImage = small.makeImage()!
let side = 70, top = 46, bottom = 94
let framed = canvas(winW + 2 * side, winH + top + bottom)
let window = CGRect(x: side, y: bottom, width: winW, height: winH)
let radius: CGFloat = 16
let outline = CGPath(roundedRect: window, cornerWidth: radius, cornerHeight: radius, transform: nil)
framed.saveGState()
framed.setShadow(offset: CGSize(width: 0, height: -22), blur: 56, color: color(0x000000, dark ? 0.55 : 0.28))
framed.addPath(outline)
framed.setFillColor(color(dark ? 0x111111 : 0xffffff))
framed.fillPath()
framed.restoreGState()
framed.saveGState()
framed.addPath(outline)
framed.clip()
framed.draw(smallImage, in: window)
framed.restoreGState()
framed.addPath(
    CGPath(
        roundedRect: window.insetBy(dx: 0.5, dy: 0.5), cornerWidth: radius, cornerHeight: radius,
        transform: nil))
framed.setStrokeColor(dark ? color(0xffffff, 0.16) : color(0x000000, 0.14))
framed.setLineWidth(1)
framed.strokePath()
save(framed.makeImage()!, framedOut)
print("\(bareOut): \(outW)x\(outH)   \(framedOut): \(winW + 2 * side)x\(winH + top + bottom)")
