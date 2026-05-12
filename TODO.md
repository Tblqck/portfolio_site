# TODO

## Contact Form — Gmail SMTP Setup

The email sending code is in place. Three steps to activate it:

1. **Create a Gmail App Password**
   - Go to myaccount.google.com → Security → 2-Step Verification → App passwords
   - Create one named "portfolio site"
   - You get a 16-character code like `xxxx xxxx xxxx xxxx`

2. **Create a `.env` file** in the project root
   ```
   SMTP_USER=yourgmail@gmail.com
   SMTP_PASS=xxxxxxxxxxxxxxxxxxxx
   CONTACT_TO=hansonabasiekeme2@gmail.com
   SECRET_KEY=any-long-random-string
   ```

3. **Restart the app**
