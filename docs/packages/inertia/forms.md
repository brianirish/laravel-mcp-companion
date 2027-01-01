Source: https://laravel.com/inertia/docs/3.x/forms.md

# Forms

Inertia provides two primary ways to build forms: the `<Form>` component and the `useForm` helper. Both integrate with your server-side framework's validation and handle form submissions without full page reloads.

## Sections (63.0 KB full document)

This document is split into addressable verbatim sections (< 35 KB each). The complete unsplit document is available at [full document (63.0 KB)](https://laravel.com/inertia/docs/forms/full.md).

### 1. Form Component (Part 1) (26.8 KB)
Vue, React, and Svelte Form component that uses Inertia to avoid full page reloads with automatic data binding and precognition-based field validation via validate() helper.
Subheadings: Wayfinder · Default Values · Checkbox Inputs · Slot Props · Props and Options · Events · Resetting the Form · Setting New Default Values
Mentions: `form component`, `form`, `component`, `email`, `resetonsuccess`, `resetonerror`, `defaultvalue`, `formref`, `disablewhileprocessing`, `cancelonunmount`, `useformcontext`, `defaultchecked`, `setdefaultsonsuccess`, `handle submit`, `dotted key`, `dotted key notation`
Symbols: `onChange`, `bind:`, `defaultValue`, `defaultChecked`, `reset()`, `isDirty`, `useForm`, `disableWhileProcessing`, `resetOnSuccess`, `resetOnError`
[Section 1 verbatim](https://laravel.com/inertia/docs/forms/sections/1-form-component-part-1.md)

### 2. Form Component (Part 2) (7.8 KB)
Form component slot props expose errors, invalid(), validate(), and validating state; validation timeout and validateFiles option control validation behavior.
Mentions: `form`, `form component`, `component`, `email`, `gotonextstep`, `onvalidationerror`, `touched fields`, `onblur`, `showerrors`, `touched`, `validationtimeout`, `validatefiles`, `onsuccess`, `htmlfor`, `withallerrors`, `onchange`
Symbols: `valid()`, `touch()`, `validate()`, `touched()`, `reset()`
[Section 2 verbatim](https://laravel.com/inertia/docs/forms/sections/2-form-component-part-2.md)

### 3. Form Helper (21.3 KB)
useForm helper provides programmatic form control with data binding, post/put/patch/delete methods, processing state, errors object, and precognition support.
Subheadings: Form Errors · Resetting the Form · Setting New Default Values · Form Field Change Tracking · Canceling Form Submissions · Form Data and History State · Wayfinder · Precognition
Mentions: `form helper`, `form`, `helper`, `email`, `clearerrors`, `anotherfield`, `resetandclearerrors`, `setdefaults`, `touched fields`, `onblur`, `useform`, `seterror`, `edituser`, `loginform`, `const form`, `dontremember`
Symbols: `useForm`, `preserveState`, `preserveScroll`, `onSuccess`, `useForm()`, `submit()`, `transform()`, `request.validate::<T>()`, `invalid!`, `r.Validate[T]()`
[Section 3 verbatim](https://laravel.com/inertia/docs/forms/sections/3-form-helper.md)

### 4. Server-Side Responses (2.9 KB)
Redirect-based form responses in Laravel Rust, Go, and PHP automatically handle validation and success flows without XHR response inspection.
Mentions: `server-side`, `responses`, `email`, `redirect`, `firstname`, `lastname`, `storeuser`, `useform`, `pub`, `userscontroller`, `form`, `inertia`, `form component`, `web.fail`, `validation`, `func`
Symbols: `useForm`
[Section 4 verbatim](https://laravel.com/inertia/docs/forms/sections/4-server-side-responses.md)

### 5. Server-Side Validation (0.6 KB)
Validation errors automatically populate the errors object; Inertia handles server-side validation as part of redirect flow without 422 status checks.
Mentions: `server-side validation`, `server-side`, `validation`, `status code`, `error bags`, `bags`, `useform`, `validation errors`, `form component`, `error`, `form submissions`, `form`, `error handling`, `helper`, `component`, `inertia`
Symbols: `useForm`
[Section 5 verbatim](https://laravel.com/inertia/docs/forms/sections/5-server-side-validation.md)

### 6. Manual Form Submissions (2.4 KB)
Direct router.post/put/patch/delete methods submit forms manually without Form component or useForm helper using reactive state.
Mentions: `manual form`, `submissions`, `form submissions`, `form`, `manual`, `email`, `handlechange`, `htmlfor`, `handle submit`, `submit`, `v-model`, `onchange`, `function submit`, `router.post`, `input`, `router`
Symbols: `useForm`
[Section 6 verbatim](https://laravel.com/inertia/docs/forms/sections/6-manual-form-submissions.md)

### 7. File Uploads (0.4 KB)
File uploads automatically convert request data to FormData in Form component, useForm helper, and manual router submissions.
Mentions: `file uploads`, `uploads`, `progress tracking`, `useform`, `formdata`, `form component`, `form submissions`, `making requests`, `form`, `router`, `helper`, `manual`, `component`, `inertia`, `object`, `requests`
Symbols: `FormData`, `useForm`
[Section 7 verbatim](https://laravel.com/inertia/docs/forms/sections/7-file-uploads.md)

### 8. Optimistic Updates (0.3 KB)
Form component and useForm helper support optimistic UI updates that reflect changes immediately before server responds.
Mentions: `optimistic`, `optimistic updates`, `useform`, `form component`, `helper`, `component`, `immediately`, `form`, `ui`
Symbols: `useForm`
[Section 8 verbatim](https://laravel.com/inertia/docs/forms/sections/8-optimistic-updates.md)

### 9. Non-Inertia Submissions (0.4 KB)
useHttp hook handles standalone HTTP requests without page visits; plain XHR and fetch requests supported as alternative to Inertia form submission.
Mentions: `submissions`, `usehttp`, `xhr`, `useform`, `requests`, `submit`, `visits`, `library`, `fetch`, `inertia`, `http`
Symbols: `useHttp`, `useForm`
[Section 9 verbatim](https://laravel.com/inertia/docs/forms/sections/9-non-inertia-submissions.md)
