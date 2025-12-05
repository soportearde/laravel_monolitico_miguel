@php
    use Illuminate\Support\Facades\Auth;
@endphp

<!doctype html>
<html lang="es">

<head>
    <meta charset="UTF-8">
    <title>@yield('title', 'Change.org')</title>

    <link rel="stylesheet" href="{{ asset('css/style.css') }}">

    <link
        href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css"
        rel="stylesheet"
    >

</head>
<body>

{{-- NAVBAR --}}
@include('partials.nav')

{{-- CONTENIDO VARIABLE --}}
<main>
    @yield('content')
</main>
<br>

{{-- FOOTER --}}
@include('partials.footer')

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>

</body>
</html>
