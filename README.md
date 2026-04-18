# AI Assistant Platform

A comprehensive AI-powered assistant platform built with Streamlit, offering various AI services including voice synthesis, voice cloning, video processing, digital avatar, and more.

## Features

- **Smart Interaction**: AI-powered chat and content creation
- **Digital Avatar**: Create and customize digital human avatars
- **Voice Cloning**: Clone voices from short audio samples
- **Voice Synthesis**: Multi-language TTS services
- **Video Processing**: Video face swapping, translation, and more
- **Audio Processing**: Voice conversion, vocal separation
- **Image Processing**: Background removal, image effects, AI drawing

## Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **AI/ML**: OpenAI, Moonshot AI, various voice/video processing APIs

## Requirements

- Python 3.10+
- See `requirements.txt` for dependencies

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/assistant-ai.git
cd assistant-ai
```

2. Create a virtual environment:
```bash
conda create -n ai-assistant python=3.10
conda activate ai-assistant
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:

Copy `.env.example` to `.env` and fill in your API keys:
```bash
cp .env.example .env
```

Edit `.env` with your actual API keys:
- OpenAI API Key
- Moonshot AI API Key
- Other service API keys

5. Configure Streamlit secrets:

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`:
```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

## Usage

Start the application:
```bash
streamlit run Home.py
```

Access the web interface at `http://localhost:8501`

## Project Structure

```
assistant-ai/
├── services/           # AI service modules
├── util/              # Utility functions
├── authenticator/     # Authentication module
├── test/              # Test files
├── deprecated/        # Deprecated features
├── assets/            # Static assets (images, audio, video)
├── .streamlit/        # Streamlit configuration
└── Home.py            # Main application entry
```

## Configuration

### Streamlit Configuration

Edit `.streamlit/config.toml` to customize:
- Server port
- Upload size limits
- Theme colors

### API Services

The platform integrates with multiple AI service providers. Each service may require:
- API keys
- Access tokens
- Service-specific configuration

## Development

### Running Tests

```bash
python -m pytest test/
```

### Adding New Services

1. Create a new service file in `services/`
2. Implement the required functions
3. Add the service to the menu in `Home.py`

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

If you encounter any issues, please open an issue on GitHub.

## NOTE

 backend API not open source yet，so you should deploy your own backend API



 DOCS:
 https://mp.weixin.qq.com/s?__biz=MzI3ODU3MzQ2Ng==&tempkey=MTM3MF9BdUhMZ2t2N3pRYTRSc3lYWl9Wa1o1WndwYUxPOEJpUEl5Q3NCYWxDdHc0NUNLT1NRNFZHRkZmMFpLQThHM0wtcWdyckpuVnpkbDR4amd3YmNuOWloNzlqWm9xaUc1RVoxWVBOR1RrOXFsbWN3TnI5Y0FZSnNQRno2X0gwOGQwUjlqNTgwZVhEZWp3ZWFsc3ZjcnExd0ZtUDUzTnZoeHZpWmZkOVZRfn4%3D
