# Template for the tap gabe-maxxing/homebrew-tap (Formula/crowzip.rb).
# Fill url + sha256 from the GitHub Release after the first v* tag.
class Crowzip < Formula
  desc "Zip for AI messages: tokenizer-aware compression and the .crow format"
  homepage "https://github.com/gabe-maxxing/crowzip"
  version "0.2.0"
  license "MIT"
  on_macos do
    on_arm do
      url "https://github.com/gabe-maxxing/crowzip/releases/download/v0.2.0/crowzip-macos-arm64"
      sha256 "FILL_ME"
    end
    on_intel do
      url "https://github.com/gabe-maxxing/crowzip/releases/download/v0.2.0/crowzip-macos-x86_64"
      sha256 "FILL_ME"
    end
  end
  on_linux do
    on_arm do
      url "https://github.com/gabe-maxxing/crowzip/releases/download/v0.2.0/crowzip-linux-arm64"
      sha256 "FILL_ME"
    end
    on_intel do
      url "https://github.com/gabe-maxxing/crowzip/releases/download/v0.2.0/crowzip-linux-x86_64"
      sha256 "FILL_ME"
    end
  end
  def install
    bin.install Dir["crowzip-*"].first => "crowzip"
  end
  test do
    (testpath/"t.txt").write "hello crow"
    system bin/"crowzip", "pack", "t.txt", "-o", "t.crow"
    assert_match "CROW", File.binread(testpath/"t.crow")[0, 4]
  end
end
