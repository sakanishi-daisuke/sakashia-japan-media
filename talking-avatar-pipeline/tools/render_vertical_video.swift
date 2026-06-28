import Foundation
import AVFoundation
import CoreGraphics
import CoreText
import ImageIO

struct Cue {
    let start: Double
    let end: Double
    let text: String
}

func loadJSON(_ path: String) throws -> [String: Any] {
    let data = try Data(contentsOf: URL(fileURLWithPath: path))
    guard let obj = try JSONSerialization.jsonObject(with: data) as? [String: Any] else {
        throw NSError(domain: "Render", code: 1, userInfo: [NSLocalizedDescriptionKey: "Invalid JSON"])
    }
    return obj
}

func loadCues(_ path: String) throws -> [Cue] {
    let obj = try loadJSON(path)
    guard let cueObjects = obj["cues"] as? [[String: Any]] else { return [] }
    return cueObjects.compactMap { item in
        guard let start = item["start"] as? Double,
              let end = item["end"] as? Double,
              let text = item["wrapped_text"] as? String else { return nil }
        return Cue(start: start, end: end, text: text)
    }
}

func loadImage(_ path: String) -> CGImage? {
    let url = URL(fileURLWithPath: path)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(source, 0, nil)
}

func currentCue(_ cues: [Cue], time: Double) -> Cue? {
    return cues.first { time >= $0.start && time <= $0.end }
}

func drawText(_ text: String, in rect: CGRect, context: CGContext, fontSize: CGFloat, color: CGColor, alignment: CTTextAlignment = .center) {
    context.textMatrix = .identity
    let font = CTFontCreateWithName("Helvetica-Bold" as CFString, fontSize, nil)
    let attrs = [
        kCTFontAttributeName: font,
        kCTForegroundColorAttributeName: color
    ] as CFDictionary
    let lines = text.split(separator: "\n", omittingEmptySubsequences: false).map(String.init)
    let lineHeight = fontSize * 1.18
    let totalHeight = CGFloat(lines.count) * lineHeight
    var y = rect.midY + totalHeight / 2.0 - lineHeight
    for lineText in lines {
        let attributed = CFAttributedStringCreate(nil, lineText as CFString, attrs)!
        let line = CTLineCreateWithAttributedString(attributed)
        let bounds = CTLineGetBoundsWithOptions(line, [])
        let x: CGFloat
        if alignment == .center {
            x = rect.midX - bounds.width / 2.0
        } else {
            x = rect.minX
        }
        context.textPosition = CGPoint(x: x, y: y)
        CTLineDraw(line, context)
        y -= lineHeight
    }
}

func createPixelBuffer(width: Int, height: Int) -> CVPixelBuffer? {
    var buffer: CVPixelBuffer?
    let attrs: [String: Any] = [
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ]
    CVPixelBufferCreate(kCFAllocatorDefault, width, height, kCVPixelFormatType_32ARGB, attrs as CFDictionary, &buffer)
    return buffer
}

func renderSilentVideo(input: [String: Any], outputURL: URL, includeSubtitles: Bool) throws {
    let width = input["width"] as? Int ?? 1080
    let height = input["height"] as? Int ?? 1920
    let fps = input["fps"] as? Int ?? 30
    let duration = input["duration_sec"] as? Double ?? 40.0
    let title = input["title"] as? String ?? "Sakashia Japan"
    let avatarPath = input["avatar_file"] as? String ?? ""
    let cuesPath = input["cues_file"] as? String ?? ""
    let cues = try loadCues(cuesPath)
    guard let avatar = loadImage(avatarPath) else {
        throw NSError(domain: "Render", code: 2, userInfo: [NSLocalizedDescriptionKey: "Could not load avatar image"])
    }

    try? FileManager.default.removeItem(at: outputURL)
    let writer = try AVAssetWriter(outputURL: outputURL, fileType: .mov)
    let settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.jpeg,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [
            AVVideoQualityKey: 0.86
        ]
    ]
    let inputWriter = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
    inputWriter.expectsMediaDataInRealTime = false
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inputWriter, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height
    ])
    writer.add(inputWriter)
    writer.startWriting()
    writer.startSession(atSourceTime: .zero)

    let totalFrames = max(1, Int(ceil(duration * Double(fps))))
    let frameDuration = CMTime(value: 1, timescale: CMTimeScale(fps))
    let colorSpace = CGColorSpaceCreateDeviceRGB()

    for frame in 0..<totalFrames {
        while !inputWriter.isReadyForMoreMediaData {
            Thread.sleep(forTimeInterval: 0.002)
        }
        guard let pixelBuffer = createPixelBuffer(width: width, height: height) else { continue }
        CVPixelBufferLockBaseAddress(pixelBuffer, [])
        if let base = CVPixelBufferGetBaseAddress(pixelBuffer) {
            let bytesPerRow = CVPixelBufferGetBytesPerRow(pixelBuffer)
            if let context = CGContext(data: base, width: width, height: height, bitsPerComponent: 8, bytesPerRow: bytesPerRow, space: colorSpace, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue) {
                let w = CGFloat(width)
                let h = CGFloat(height)
                context.setFillColor(CGColor(red: 0.957, green: 0.945, blue: 0.925, alpha: 1.0))
                context.fill(CGRect(x: 0, y: 0, width: w, height: h))

                context.setFillColor(CGColor(red: 0.08, green: 0.09, blue: 0.11, alpha: 1.0))
                context.fill(CGRect(x: 0, y: 0, width: w, height: 154))
                context.setFillColor(CGColor(red: 0.78, green: 0.18, blue: 0.13, alpha: 1.0))
                context.fill(CGRect(x: 0, y: h - 18, width: w, height: 18))

                drawText("Sakashia Japan", in: CGRect(x: 70, y: h - 118, width: w - 140, height: 58), context: context, fontSize: 42, color: CGColor(red: 0.08, green: 0.09, blue: 0.11, alpha: 1.0))
                drawText("Real Life in Japan", in: CGRect(x: 70, y: h - 172, width: w - 140, height: 42), context: context, fontSize: 28, color: CGColor(red: 0.45, green: 0.12, blue: 0.10, alpha: 1.0))

                let progress = Double(frame) / Double(max(1, totalFrames - 1))
                let zoom = 1.0 + 0.025 * sin(progress * Double.pi * 2.0)
                let avatarTargetWidth = w * 0.84 * CGFloat(zoom)
                let avatarAspect = CGFloat(avatar.height) / CGFloat(avatar.width)
                let avatarTargetHeight = avatarTargetWidth * avatarAspect
                let avatarX = (w - avatarTargetWidth) / 2.0
                let avatarY = h * 0.22
                let avatarRect = CGRect(x: avatarX, y: avatarY, width: avatarTargetWidth, height: min(avatarTargetHeight, h * 0.68))
                context.draw(avatar, in: avatarRect)

                let seconds = Double(frame) / Double(fps)
                if includeSubtitles, let cue = currentCue(cues, time: seconds) {
                    let boxHeight: CGFloat = cue.text.contains("\n") ? 172 : 116
                    let boxRect = CGRect(x: 70, y: 230, width: w - 140, height: boxHeight)
                    context.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 0.66))
                    context.fill(boxRect)
                    drawText(cue.text, in: CGRect(x: 96, y: boxRect.minY + 24, width: w - 192, height: boxHeight - 44), context: context, fontSize: 54, color: CGColor(red: 1, green: 1, blue: 1, alpha: 1.0))
                } else if !includeSubtitles {
                    drawText(title, in: CGRect(x: 90, y: 220, width: w - 180, height: 100), context: context, fontSize: 44, color: CGColor(red: 0.08, green: 0.09, blue: 0.11, alpha: 1.0))
                }
            }
        }
        CVPixelBufferUnlockBaseAddress(pixelBuffer, [])
        let time = CMTimeMultiply(frameDuration, multiplier: Int32(frame))
        adaptor.append(pixelBuffer, withPresentationTime: time)
    }
    inputWriter.markAsFinished()
    let semaphore = DispatchSemaphore(value: 0)
    writer.finishWriting {
        semaphore.signal()
    }
    semaphore.wait()
    if writer.status != .completed {
        throw writer.error ?? NSError(domain: "Render", code: 3, userInfo: [NSLocalizedDescriptionKey: "Video writer failed"])
    }
}

func combineAudio(videoURL: URL, audioURL: URL, outputURL: URL) throws {
    try? FileManager.default.removeItem(at: outputURL)
    let composition = AVMutableComposition()
    let videoAsset = AVURLAsset(url: videoURL)
    let audioAsset = AVURLAsset(url: audioURL)
    guard let videoTrack = videoAsset.tracks(withMediaType: .video).first else {
        throw NSError(domain: "Render", code: 4, userInfo: [NSLocalizedDescriptionKey: "No video track"])
    }
    let duration = videoAsset.duration
    let compVideo = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)
    try compVideo?.insertTimeRange(CMTimeRange(start: .zero, duration: duration), of: videoTrack, at: .zero)
    compVideo?.preferredTransform = videoTrack.preferredTransform

    if let audioTrack = audioAsset.tracks(withMediaType: .audio).first {
        let compAudio = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)
        try compAudio?.insertTimeRange(CMTimeRange(start: .zero, duration: min(audioAsset.duration, duration)), of: audioTrack, at: .zero)
    }

    guard let exporter = AVAssetExportSession(asset: composition, presetName: AVAssetExportPresetPassthrough) else {
        throw NSError(domain: "Render", code: 5, userInfo: [NSLocalizedDescriptionKey: "Could not create exporter"])
    }
    exporter.outputURL = outputURL
    exporter.outputFileType = .mov
    let semaphore = DispatchSemaphore(value: 0)
    exporter.exportAsynchronously {
        semaphore.signal()
    }
    semaphore.wait()
    if exporter.status != .completed {
        throw exporter.error ?? NSError(domain: "Render", code: 6, userInfo: [NSLocalizedDescriptionKey: "Export failed"])
    }
}

func runAVConvert(sourceURL: URL, outputURL: URL) throws {
    try? FileManager.default.removeItem(at: outputURL)
    let process = Process()
    process.executableURL = URL(fileURLWithPath: "/usr/bin/avconvert")
    process.arguments = [
        "--source", sourceURL.path,
        "--preset", "PresetHighestQuality",
        "--output", outputURL.path,
        "--replace"
    ]
    let pipe = Pipe()
    process.standardError = pipe
    process.standardOutput = pipe
    try process.run()
    process.waitUntilExit()
    if process.terminationStatus != 0 {
        let data = pipe.fileHandleForReading.readDataToEndOfFile()
        let message = String(data: data, encoding: .utf8) ?? "avconvert failed"
        throw NSError(domain: "Render", code: 7, userInfo: [NSLocalizedDescriptionKey: message])
    }
}

if CommandLine.arguments.count < 4 {
    fputs("usage: swift render_vertical_video.swift render_input.json output.mp4 includeSubtitles\n", stderr)
    exit(2)
}

do {
    let inputPath = CommandLine.arguments[1]
    let finalOutput = URL(fileURLWithPath: CommandLine.arguments[2])
    let includeSubtitles = CommandLine.arguments[3].lowercased() == "true"
    let input = try loadJSON(inputPath)
    let audioPath = input["audio_file"] as? String ?? ""
    let tempVideo = finalOutput.deletingLastPathComponent().appendingPathComponent("tmp_silent_\(UUID().uuidString).mov")
    let tempCombined = finalOutput.deletingLastPathComponent().appendingPathComponent("tmp_combined_\(UUID().uuidString).mov")
    try renderSilentVideo(input: input, outputURL: tempVideo, includeSubtitles: includeSubtitles)
    try combineAudio(videoURL: tempVideo, audioURL: URL(fileURLWithPath: audioPath), outputURL: tempCombined)
    try runAVConvert(sourceURL: tempCombined, outputURL: finalOutput)
    try? FileManager.default.removeItem(at: tempVideo)
    try? FileManager.default.removeItem(at: tempCombined)
    exit(0)
} catch {
    fputs("render failed: \(error)\n", stderr)
    exit(1)
}
