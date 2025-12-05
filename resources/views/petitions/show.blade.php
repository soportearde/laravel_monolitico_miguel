@extends('layouts.public')

@section('title', $petition->title)

@section('content')

    <div class="container py-5">
        <div class="d-flex justify-content-start mb-3">
            <a href="{{ '/petitions' }}" class="btn btn-outline-dark rounded-3 px-3">
                Atrás
            </a>
        </div>

        {{-- Título --}}
        <h1 class="fw-bold mb-2">{{ $petition->title }}</h1>

        {{-- Destinatario --}}
        <p class="text-muted">
            Dirigida a:
            <strong>{{ $petition->destinatary }}</strong>
        </p>

        {{-- Imagen principal --}}
        @php
            $image = $petition->files->first()->file_path ?? null;
        @endphp

        <div class="text-center my-4">
            <img src="{{ $image ? asset('assets/images/petitions/' . $image) : asset('assets/no-image.jpg') }}"
                 class="img-fluid rounded shadow"
                 style="max-height: 380px; object-fit: cover;">
        </div>

        {{-- Información general --}}
        <div class="mb-4">
            <span class="badge bg-danger">Categoría: {{ $petition->category->name }}</span>
            <span class="badge bg-secondary">Firmas: {{ $petition->signeds }}</span>
            <span class="badge bg-info">Estado: {{ ucfirst($petition->status) }}</span>
        </div>

        {{-- Descripción --}}
        <div class="card shadow-sm mb-4">
            <div class="card-body">
                <h4 class="fw-bold mb-3">Descripción de la petición</h4>
                <p class="fs-5">{{ $petition->description }}</p>
            </div>
        </div>

        {{-- Información del creador --}}
        <div class="card shadow-sm mb-5">
            <div class="card-body d-flex align-items-center">

                {{-- Avatar del creador --}}
                @php
                    $avatar = $petition->user->avatar ?? null;
                @endphp

                <img src="{{ $avatar ? asset('assets/images/users/' . $avatar) : asset('assets/foto_perfil.jpg') }}"
                     class="rounded-circle me-3"
                     style="width: 60px; height: 60px; object-fit: cover;">

                <div>
                    <h6 class="fw-bold mb-0">{{ $petition->user->name }}</h6>
                    <small class="text-muted">Creó esta petición el {{ optional($petition->created_at)->format('d/m/Y') ?? 'Sin fecha' }}
                    </small>
                </div>

            </div>
        </div>


        {{-- Botón para firmar --}}
        <form action="{{ route('petitions.sign', $petition->id) }}" method="POST" class="text-center">
            @csrf
            <button class="btn btn-danger btn-lg px-5 py-2">
                Firmar esta petición
            </button>
        </form>

    </div>

@endsection
