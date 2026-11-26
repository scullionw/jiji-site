// Refresh the social card: keep its text half, replace the window on the
// right with the current dark screenshot.
//   swift og.swift <old og.png> <site-dark.png> <out.png>
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
func load(_ path: String) -> CGImage {
    let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil)!
    return CGImageSourceCreateImageAtIndex(source, 0, nil)!
}
let card = load(args[1]), shot = load(args[2])
let w = card.width, h = card.height
let ctx = CGContext(
    data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
    space: CGColorSpace(name: CGColorSpace.sRGB)!,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.interpolationQuality = .high
ctx.draw(card, in: CGRect(x: 0, y: 0, width: w, height: h))

// The card's ground, read from a corner pixel.
let probe = CGContext(
    data: nil, width: 1, height: 1, bitsPerComponent: 8, bytesPerRow: 4,
    space: CGColorSpace(name: CGColorSpace.sRGB)!,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
probe.draw(card, in: CGRect(x: -4, y: -4, width: w, height: h))
let px = probe.data!.assumingMemoryBound(to: UInt8.self)
let ground = CGColor(
    srgbRed: CGFloat(px[0]) / 255, green: CGFloat(px[1]) / 255, blue: CGFloat(px[2]) / 255, alpha: 1)

let scaleBy = CGFloat(w) / 1200  // the card may be 1x or 2x
let left = 581 * scaleBy, top = 93 * scaleBy
ctx.setFillColor(ground)
ctx.fill(CGRect(x: left - 12 * scaleBy, y: 0, width: CGFloat(w), height: CGFloat(h) - top + 12 * scaleBy))

let winW = 1140 * scaleBy
let winH = winW * CGFloat(shot.height) / CGFloat(shot.width)
let window = CGRect(x: left, y: CGFloat(h) - top - winH, width: winW, height: winH)
let radius = 10 * scaleBy
let outline = CGPath(roundedRect: window, cornerWidth: radius, cornerHeight: radius, transform: nil)
ctx.saveGState()
ctx.addPath(outline)
ctx.clip()
ctx.draw(shot, in: window)
ctx.restoreGState()
ctx.addPath(
    CGPath(
        roundedRect: window.insetBy(dx: 0.5, dy: 0.5), cornerWidth: radius, cornerHeight: radius,
        transform: nil))
ctx.setStrokeColor(CGColor(srgbRed: 1, green: 1, blue: 1, alpha: 0.16))
ctx.setLineWidth(1)
ctx.strokePath()

let out = CGImageDestinationCreateWithURL(
    URL(fileURLWithPath: args[3]) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(out, ctx.makeImage()!, nil)
CGImageDestinationFinalize(out)
