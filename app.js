const express = require('express');
const multer = require('multer');
const bodyParser = require('body-parser');
const cors = require('cors');
const path = require('path');
const session = require('express-session');
const fs = require('fs');
const axios = require('axios');
const FormData = require('form-data');

const app = express();
const port = process.env.PORT || 3000;
const apiBaseUrl = process.env.API_BASE_URL || 'http://localhost:8001';

app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, 'public')));

app.use(session({
    secret: process.env.SESSION_SECRET || 'dummy-secret-key',
    resave: false,
    saveUninitialized: true,
    cookie: { secure: false },
}));

const upload = multer({ dest: 'uploads/' });

const dummyUser = {
    username: 'testuser',
    password: 'password123',
};

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'login.html'));
});

app.post('/login', (req, res) => {
    const { username, password } = req.body;

    if (username === dummyUser.username && password === dummyUser.password) {
        req.session.user = dummyUser;
        res.status(200).send('Login successful');
    } else {
        res.status(401).send('Invalid username or password');
    }
});

app.get('/upload.html', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'upload.html'));
});

app.get('/mriCt.html', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'mriCt.html'));
});

let resultData = {};

const proxyTransformRequest = async (req, res, endpoint) => {
    if (!req.file || !req.file.path) {
        return res.status(400).send('No image file uploaded.');
    }

    const form = new FormData();
    form.append('image', fs.createReadStream(req.file.path), {
        filename: path.basename(req.file.path),
        contentType: 'image/png',
    });

    try {
        const response = await axios.post(`${apiBaseUrl}${endpoint}`, form, {
            headers: form.getHeaders(),
        });

        resultData = response.data;
        resultData.uploadedImage = fs.readFileSync(req.file.path, { encoding: 'base64' });
        res.json(resultData);
    } catch (error) {
        console.error(`Error transforming image: ${error.message}`);
        res.status(500).send('Error transforming image');
    } finally {
        if (fs.existsSync(req.file.path)) {
            fs.unlinkSync(req.file.path);
        }
    }
};

app.post('/transform', upload.single('image'), async (req, res) => {
    await proxyTransformRequest(req, res, '/transform/');
});

app.post('/transform2', upload.single('image'), async (req, res) => {
    await proxyTransformRequest(req, res, '/transform2/');
});

app.get('/get-result', (req, res) => {
    res.json(resultData);
});

app.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});
