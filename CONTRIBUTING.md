# Contributing to AI Assistant

Thank you for your interest in contributing!

## How to Contribute

### Reporting Bugs

- Search existing issues before creating a new one
- Use a clear and descriptive title
- Include as much relevant information as possible
- Include steps to reproduce the bug

### Suggesting Features

- Use a clear and descriptive title
- Provide a detailed description of the proposed feature
- Explain why this feature would be useful

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests if applicable
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/assistant-ai.git
cd assistant-ai

# Create virtual environment
conda create -n ai-assistant python=3.10
conda activate ai-assistant

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env
# Edit .env with your API keys

# Run the application
streamlit run Home.py
```

## Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings for new functions and classes

## License

By contributing, you agree that your contributions will be licensed under the MIT License.