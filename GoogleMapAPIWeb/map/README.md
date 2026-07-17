# Google Maps Distance Matrix API Web Tool

A React-based web application that calculates distance and travel time between two addresses using the Google Maps Distance Matrix API.

## Features

- Calculate distance between two addresses in kilometers
- Calculate estimated travel time in minutes
- Support multiple travel modes: Driving, Walking, and Transit
- Error handling for invalid or incomplete addresses
- Test cases included for validation

## Prerequisites

- Node.js (v14 or higher recommended)
- npm or yarn package manager
- **Global VPN proxy may be required** when running the application, especially if Google Maps API or CORS proxy services are restricted in your region

## Installation

1. Clone or download this project
2. Navigate to the project directory:
   ```bash
   cd map
   ```
3. Install dependencies:
   ```bash
   npm install
   ```

## Starting the Project

Run the development server:
```bash
npm start
```

The application will open in your browser at `http://localhost:3000`

## Building for Production

```bash
npm run build
```

This creates an optimized production build in the `build` folder.

## Project Structure

```
map/
├── public/              # Static assets
│   ├── index.html      # HTML template
│   └── ...
├── src/                # Source code
│   ├── App.js          # Main application component
│   ├── App.css         # App styles
│   ├── UI.js           # Main interface and API logic
│   ├── UI.css          # UI styles
│   ├── config.js       # Configuration file
│   ├── index.js        # Application entry point
│   └── index.css       # Global styles
├── package.json        # Project dependencies and scripts
└── README.md          # This file
```

## File Descriptions

### `src/App.js`
Main application component that renders the page header and title, and includes the `Interface` component.

### `src/UI.js`
Core component containing:
- **DataInfo class**: Stores origin, destination, travel mode, distance, and time data
- **Interface class**: Handles user input, API calls, and result display
  - `handleChange()`: Processes user input and initiates API call
  - `DisMatrixAPI()`: Makes request to Google Maps Distance Matrix API
  - `update()`: Updates UI with results or error messages
  - `render()`: Renders the input form and result display

### `src/index.js`
Application entry point that renders the React app to the DOM.

### `src/config.js`
Configuration file for API settings and constants.

### `public/index.html`
HTML template that serves as the entry point for the React application.

## Implementation Principles

### API Integration

The application uses the **Google Maps Distance Matrix API** to calculate distances and travel times:

1. **API Endpoint**: `https://maps.googleapis.com/maps/api/distancematrix/json`
2. **Parameters**:
   - `origins`: Starting address
   - `destinations`: Ending address
   - `mode`: Travel mode (DRIVING, WALKING, TRANSIT)
   - `units`: Measurement units (imperial/metric)
   - `key`: API key

### CORS Handling

The application uses a CORS proxy to resolve cross-origin resource sharing restrictions that occur when making API requests directly from the browser to Google Maps.

**Why a proxy is needed:**
- Browsers enforce CORS security policies that block direct frontend calls to certain APIs
- The proxy server adds appropriate CORS headers to allow the request to succeed

**Proxy URL:** `https://cors-anywhere.herokuapp.com/`

**Troubleshooting proxy failures:**

If you encounter proxy request failures (e.g., 403 Forbidden errors), the demo proxy may require temporary access authorization:

1. Visit `https://cors-anywhere.herokuapp.com/corsdemo`
2. Click the "Request temporary access to the demo server" button
3. Wait for the access to be activated
4. Retry your application request

> **Note:** The cors-anywhere demo server is for development/testing purposes only. For production deployment, consider setting up your own proxy server or using backend API calls instead.

### Data Flow

1. User enters origin and destination addresses
2. User selects travel mode (Driving/Walking/Transit)
3. On "Search" button click:
   - Input values are captured
   - `DataInfo` object is created with inputs
   - `DisMatrixAPI()` is called with the data
4. API request is made via XMLHttpRequest
5. Response is parsed and validated:
   - `OK` status: Display distance (km) and time (minutes)
   - `ZERO_RESULTS`: Show error for incomplete addresses
   - Other errors: Display appropriate error message

### Test Cases

Six test cases are provided in `UI.js` (lines 76-104). To test:
1. Comment out the desired test case
2. Click the Search button

Test scenarios:
1. Valid addresses with DRIVING mode
2. Valid addresses with WALKING mode
3. Valid addresses with TRANSIT mode
4. Incomplete/invalid address format
5. Empty inputs
6. Nonsensical address input

## Dependencies

- **react**: ^18.2.0 - React framework
- **react-dom**: ^18.2.0 - React DOM rendering
- **axios**: ^1.2.3 - HTTP client (alternative to XMLHttpRequest)
- **bootstrap**: ^5.2.3 - UI styling framework
- **react-bootstrap**: ^2.7.0 - Bootstrap components for React
- **@googlemaps/js-api-loader**: ^1.15.1 - Google Maps API loader

## API Key

The application uses a Google Maps API key. For production use, you should:
1. Get your own API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Distance Matrix API
3. Replace the key in `src/UI.js` (line 4)
4. Implement proper API key security measures

## Error Handling

The application handles various error scenarios:
- Invalid address format
- Incomplete address information
- Network request failures
- API response errors

Error messages are displayed to guide users to provide more specific address information, including province and/or postal code when needed.
