class HindiVoiceAssistant {
  constructor() {
    this.isListening = false;
    this.mediaRecorder = null;
    this.audioChunks = [];
    this.audioContext = null;

    this.initializeElements();
    this.setupEventListeners();
  }

  initializeElements() {
    this.startButton = document.getElementById("startListening");
    this.recordingStatus = document.getElementById("recordingStatus");
    this.textCommand = document.getElementById("textCommand");
    this.submitText = document.getElementById("submitText");
    this.resultSection = document.getElementById("result");
    this.resultContent = document.getElementById("resultContent");
    this.errorSection = document.getElementById("error");
    this.errorContent = document.getElementById("errorContent");
  }

  setupEventListeners() {
    this.startButton.addEventListener("click", () => this.toggleListening());
    this.submitText.addEventListener("click", () => this.submitTextCommand());
    this.textCommand.addEventListener("keypress", (e) => {
      if (e.key === "Enter") {
        this.submitTextCommand();
      }
    });
  }

  async toggleListening() {
    if (this.isListening) {
      this.stopListening();
    } else {
      await this.startListening();
    }
  }

  async startListening() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

      this.mediaRecorder = new MediaRecorder(stream, {
        mimeType: "audio/webm;codecs=opus",
      });

      this.audioChunks = [];

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        this.processAudio();
        stream.getTracks().forEach((track) => track.stop());
      };

      this.mediaRecorder.start();
      this.isListening = true;
      this.startButton.classList.add("listening");
      this.recordingStatus.classList.remove("hidden");
      this.hideResults();
    } catch (error) {
      console.error("Microphone access denied:", error);
      this.showError("माइक्रोफोन एक्सेस की अनुमति दें");
    }
  }

  stopListening() {
    if (this.mediaRecorder && this.isListening) {
      this.mediaRecorder.stop();
      this.isListening = false;
      this.startButton.classList.remove("listening");
      this.recordingStatus.classList.add("hidden");
    }
  }

  async processAudio() {
    try {
      const audioBlob = new Blob(this.audioChunks, { type: "audio/webm" });
      const base64Audio = await this.blobToBase64(audioBlob);

      const response = await fetch("http://localhost:5000/process-voice", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          audio: base64Audio,
        }),
      });

      const result = await response.json();
      this.displayResult(result);
    } catch (error) {
      console.error("Error processing audio:", error);
      this.showError("ऑडियो प्रोसेस करने में त्रुटि");
    }
  }

  async submitTextCommand() {
    const command = this.textCommand.value.trim();
    if (!command) {
      this.showError("कृपया एक कमांड दर्ज करें");
      return;
    }

    try {
      const response = await fetch("http://localhost:5000/test-command", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: command,
        }),
      });

      const result = await response.json();
      this.displayResult(result);
      this.textCommand.value = "";
    } catch (error) {
      console.error("Error submitting text command:", error);
      this.showError("कमांड प्रोसेस करने में त्रुटि");
    }
  }

  displayResult(result) {
    this.hideResults();

    if (result.success) {
      this.resultContent.innerHTML = `
                <p><strong>आपने कहा:</strong> ${result.original_text}</p>
                <p><strong>कमांड प्रकार:</strong> ${result.command_type}</p>
                <p><strong>पैरामीटर्स:</strong> ${JSON.stringify(
                  result.parameters
                )}</p>
                <p class="success"><strong>परिणाम:</strong> ${
                  result.result.message
                }</p>
            `;
      this.resultSection.classList.remove("hidden");
    } else {
      this.showError(result.error || "कमांड समझने में त्रुटि");
    }
  }

  showError(message) {
    this.hideResults();
    this.errorContent.textContent = message;
    this.errorSection.classList.remove("hidden");
  }

  hideResults() {
    this.resultSection.classList.add("hidden");
    this.errorSection.classList.add("hidden");
  }

  blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }
}

// Initialize the assistant when the page loads
document.addEventListener("DOMContentLoaded", () => {
  new HindiVoiceAssistant();
});
